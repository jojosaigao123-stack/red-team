# -*- coding: utf-8 -*-
"""
OS Detection Module - 操作系统检测模块
通过多种技术识别目标操作系统
"""

import asyncio
import logging
import xml.etree.ElementTree as ET
import subprocess
from typing import List, Optional
import struct
import socket

from .models import OSInfo, OpenPort, ServiceInfo
from .config import NMAP_PATH

logger = logging.getLogger(__name__)


class OSDetector:
    """操作系统检测器"""
    
    def __init__(self):
        self._check_nmap_installed()
    
    def _check_nmap_installed(self):
        """检查nmap是否已安装"""
        try:
            subprocess.run([NMAP_PATH, '--version'], capture_output=True, timeout=5)
        except Exception as e:
            logger.warning(f"Nmap not available: {e}")
    
    async def detect_os(
        self,
        target: str,
        open_ports: List[OpenPort],
        services: List[ServiceInfo] = None
    ) -> Optional[OSInfo]:
        """
        检测操作系统
        
        Args:
            target: 目标IP
            open_ports: 开放端口列表
            services: 服务信息列表（可选）
            
        Returns:
            操作系统信息或None
        """
        logger.info(f"Detecting OS for {target}")
        
        # 方法1: 使用nmap OS检测
        os_info = await self._nmap_os_detection(target)
        
        # 方法2: TTL分析
        if not os_info or os_info.confidence < 50:
            ttl_os = await self._analyze_ttl(target)
            if ttl_os and (not os_info or os_info.confidence < 50):
                if not os_info:
                    os_info = OSInfo()
                os_info.os_family = ttl_os
                os_info.confidence = 30.0
        
        # 方法3: 服务组合分析
        if services and (not os_info or os_info.confidence < 70):
            service_os = self._analyze_services(services)
            if service_os:
                if not os_info:
                    os_info = OSInfo()
                if os_info.confidence < 50:
                    os_info.os_family = service_os
                    os_info.confidence = max(os_info.confidence, 40.0)
        
        return os_info
    
    async def _nmap_os_detection(self, target: str) -> Optional[OSInfo]:
        """
        使用nmap进行OS指纹识别
        
        Args:
            target: 目标IP
            
        Returns:
            操作系统信息或None
        """
        logger.info(f"Running nmap OS detection on {target}")
        
        cmd = [
            NMAP_PATH,
            '-O',  # OS检测
            '--osscan-guess',  # 激进猜测
            '-Pn',
            '-T4',
            '-oX', '-',
            target
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=120
            )
            
            if process.returncode != 0:
                logger.warning(f"OS detection completed with warnings: {stderr.decode()}")
            
            # 解析XML输出
            return self._parse_os_xml(stdout.decode())
            
        except asyncio.TimeoutError:
            logger.error(f"OS detection timeout for {target}")
            return None
        except Exception as e:
            logger.error(f"OS detection error: {e}", exc_info=True)
            return None
    
    def _parse_os_xml(self, xml_output: str) -> Optional[OSInfo]:
        """
        解析nmap OS检测XML输出
        
        Args:
            xml_output: XML字符串
            
        Returns:
            操作系统信息或None
        """
        try:
            root = ET.fromstring(xml_output)
            
            for host in root.findall('.//host'):
                os_elem = host.find('os')
                if os_elem is None:
                    continue
                
                # 获取OS匹配结果
                os_matches = []
                for osmatch in os_elem.findall('osmatch'):
                    name = osmatch.get('name', '')
                    accuracy = int(osmatch.get('accuracy', 0))
                    os_matches.append({
                        'name': name,
                        'accuracy': accuracy
                    })
                
                if not os_matches:
                    continue
                
                # 使用最高准确度的匹配
                best_match = max(os_matches, key=lambda x: x['accuracy'])
                
                # 提取OS家族和版本
                os_name = best_match['name']
                os_family = self._extract_os_family(os_name)
                
                # 获取OS类别
                osclass_elem = os_elem.find('.//osclass')
                if osclass_elem is not None:
                    os_type = osclass_elem.get('type', '')
                    vendor = osclass_elem.get('vendor', '')
                    osfamily = osclass_elem.get('osfamily', '')
                else:
                    os_type = ''
                    vendor = ''
                    osfamily = ''
                
                os_info = OSInfo(
                    os_family=os_family,
                    os_name=os_name,
                    confidence=float(best_match['accuracy']),
                    os_matches=os_matches
                )
                
                logger.info(f"Detected OS: {os_name} (confidence: {best_match['accuracy']}%)")
                return os_info
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse OS XML: {e}")
        except Exception as e:
            logger.error(f"Error parsing OS output: {e}")
        
        return None
    
    def _extract_os_family(self, os_name: str) -> str:
        """
        从OS名称中提取OS家族
        
        Args:
            os_name: OS名称
            
        Returns:
            OS家族
        """
        os_name_lower = os_name.lower()
        
        if 'windows' in os_name_lower:
            return 'Windows'
        elif 'linux' in os_name_lower:
            return 'Linux'
        elif 'ubuntu' in os_name_lower:
            return 'Linux'
        elif 'debian' in os_name_lower:
            return 'Linux'
        elif 'centos' in os_name_lower or 'redhat' in os_name_lower:
            return 'Linux'
        elif 'freebsd' in os_name_lower:
            return 'Unix'
        elif 'openbsd' in os_name_lower:
            return 'Unix'
        elif 'solaris' in os_name_lower:
            return 'Unix'
        elif 'mac' in os_name_lower or 'osx' in os_name_lower:
            return 'macOS'
        else:
            return 'Unknown'
    
    async def _analyze_ttl(self, target: str) -> Optional[str]:
        """
        通过TTL值分析操作系统
        
        TTL值参考:
        - Windows: 128
        - Linux: 64
        - Unix: 255
        
        Args:
            target: 目标IP
            
        Returns:
            OS家族或None
        """
        try:
            # 使用ping获取TTL
            if hasattr(socket, 'IPPROTO_ICMP'):
                # Unix/Linux
                cmd = ['ping', '-c', '1', '-W', '2', target]
            else:
                # Windows
                cmd = ['ping', '-n', '1', '-w', '2000', target]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=5
            )
            
            output = stdout.decode()
            
            # 从输出中提取TTL
            import re
            ttl_match = re.search(r'ttl[=\s]+(\d+)', output, re.IGNORECASE)
            if ttl_match:
                ttl = int(ttl_match.group(1))
                logger.info(f"Detected TTL: {ttl}")
                
                # 根据TTL判断OS
                if ttl <= 64:
                    return 'Linux'
                elif ttl <= 128:
                    return 'Windows'
                elif ttl <= 255:
                    return 'Unix'
            
        except Exception as e:
            logger.debug(f"TTL analysis failed: {e}")
        
        return None
    
    def _analyze_services(self, services: List[ServiceInfo]) -> Optional[str]:
        """
        通过服务组合分析操作系统
        
        Args:
            services: 服务信息列表
            
        Returns:
            OS家族或None
        """
        if not services:
            return None
        
        # Windows特征服务
        windows_services = {'microsoft-ds', 'msrpc', 'ms-wbt-server', 'netbios-ssn'}
        # Linux特征服务
        linux_services = {'ssh', 'apache', 'nginx'}
        # Unix特征服务
        unix_services = {'sunrpc', 'nfs'}
        
        service_names = {s.service_name.lower() for s in services}
        
        # 统计匹配数
        windows_count = len(service_names & windows_services)
        linux_count = len(service_names & linux_services)
        unix_count = len(service_names & unix_services)
        
        # 检查服务版本中的OS信息
        for service in services:
            version_lower = service.version.lower()
            if 'windows' in version_lower or 'microsoft' in version_lower:
                windows_count += 2
            elif 'linux' in version_lower or 'ubuntu' in version_lower or 'debian' in version_lower:
                linux_count += 2
            elif 'unix' in version_lower or 'bsd' in version_lower:
                unix_count += 2
        
        # 返回最高匹配的OS
        if windows_count > linux_count and windows_count > unix_count:
            logger.info(f"OS identified as Windows based on services")
            return 'Windows'
        elif linux_count > windows_count and linux_count > unix_count:
            logger.info(f"OS identified as Linux based on services")
            return 'Linux'
        elif unix_count > 0:
            logger.info(f"OS identified as Unix based on services")
            return 'Unix'
        
        return None


# 全局实例
_os_detector = None


def get_os_detector() -> OSDetector:
    """获取全局OS检测器实例"""
    global _os_detector
    if _os_detector is None:
        _os_detector = OSDetector()
    return _os_detector
