# -*- coding: utf-8 -*-
"""
Service Detection Module - 服务检测模块
检测服务类型、版本和banner信息
"""

import asyncio
import logging
import xml.etree.ElementTree as ET
import subprocess
from typing import List, Optional, Dict
import socket
import ssl

from .models import ServiceInfo, OpenPort
from .config import NMAP_PATH
from .utils import extract_version

logger = logging.getLogger(__name__)


class ServiceDetector:
    """服务检测器"""
    
    def __init__(self):
        self._check_nmap_installed()
    
    def _check_nmap_installed(self):
        """检查nmap是否已安装"""
        try:
            subprocess.run([NMAP_PATH, '--version'], capture_output=True, timeout=5)
        except Exception as e:
            logger.warning(f"Nmap not available: {e}")
    
    async def detect_service(self, target: str, port: int) -> Optional[ServiceInfo]:
        """
        检测单个端口的服务信息
        
        Args:
            target: 目标IP
            port: 端口号
            
        Returns:
            服务信息或None
        """
        logger.info(f"Detecting service on {target}:{port}")
        
        # 使用nmap进行服务版本检测
        services = await self.detect_all_services(target, [port])
        if services:
            return services[0]
        
        # 如果nmap失败，尝试banner抓取
        banner = await self.get_banner(target, port)
        if banner:
            return ServiceInfo(
                port=port,
                service_name="unknown",
                banner=banner,
                version=extract_version(banner) or ""
            )
        
        return None
    
    async def detect_all_services(self, target: str, ports: List[int]) -> List[ServiceInfo]:
        """
        检测所有端口的服务信息
        
        Args:
            target: 目标IP
            ports: 端口列表
            
        Returns:
            服务信息列表
        """
        if not ports:
            return []
        
        logger.info(f"Detecting services on {target} for {len(ports)} ports")
        
        # 限制端口数量，避免命令行过长
        # Windows命令行限制约8191字符
        MAX_PORTS = 1000  # 限制最多检测1000个端口
        
        if len(ports) > MAX_PORTS:
            logger.warning(f"Too many ports ({len(ports)}), limiting to top {MAX_PORTS}")
            # 只检测前1000个端口
            ports = sorted(ports)[:MAX_PORTS]
        
        # 构建端口列表字符串
        port_list = ','.join(map(str, ports))
        
        # 检查命令行长度
        if len(port_list) > 5000:  # 保守估计
            logger.error(f"Port list too long ({len(port_list)} chars), skipping service detection")
            return {}
        
        # 使用nmap -sV进行服务版本检测
        cmd = [
            NMAP_PATH,
            '-sV',  # 服务版本检测
            '-p', port_list,
            '-Pn',
            '--version-intensity', '7',  # 版本检测强度 (0-9)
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
                timeout=300
            )
            
            if process.returncode != 0:
                logger.warning(f"Service detection completed with warnings: {stderr.decode()}")
            
            # 解析XML输出
            services = self._parse_service_xml(stdout.decode())
            
            # 对于Web服务，检测SSL
            for service in services:
                if service.port in [443, 8443] or 'https' in service.service_name.lower():
                    ssl_info = await self._detect_ssl(target, service.port)
                    if ssl_info:
                        service.ssl_enabled = True
                        service.ssl_version = ssl_info.get('version')
            
            logger.info(f"Detected {len(services)} services")
            return services
            
        except asyncio.TimeoutError:
            logger.error(f"Service detection timeout for {target}")
            return []
        except Exception as e:
            logger.error(f"Service detection error: {e}", exc_info=True)
            return []
    
    async def get_banner(self, target: str, port: int, timeout: int = 5) -> str:
        """
        获取服务banner
        
        Args:
            target: 目标IP
            port: 端口号
            timeout: 超时时间
            
        Returns:
            Banner字符串
        """
        logger.debug(f"Grabbing banner from {target}:{port}")
        
        try:
            # 连接到目标端口
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port),
                timeout=timeout
            )
            
            # 读取banner（有些服务会主动发送）
            try:
                banner = await asyncio.wait_for(
                    reader.read(1024),
                    timeout=2
                )
                if banner:
                    banner_str = banner.decode('utf-8', errors='ignore').strip()
                    logger.debug(f"Got banner: {banner_str[:100]}")
                    writer.close()
                    await writer.wait_closed()
                    return banner_str
            except asyncio.TimeoutError:
                pass
            
            # 如果没有主动发送，尝试发送HTTP请求
            if port in [80, 8080, 8000, 8888]:
                writer.write(b'GET / HTTP/1.0\r\n\r\n')
                await writer.drain()
                
                response = await asyncio.wait_for(
                    reader.read(1024),
                    timeout=2
                )
                if response:
                    banner_str = response.decode('utf-8', errors='ignore').strip()
                    logger.debug(f"Got HTTP banner: {banner_str[:100]}")
                    writer.close()
                    await writer.wait_closed()
                    return banner_str
            
            writer.close()
            await writer.wait_closed()
            return ""
            
        except Exception as e:
            logger.debug(f"Banner grab failed for {target}:{port}: {e}")
            return ""
    
    async def _detect_ssl(self, target: str, port: int) -> Optional[Dict]:
        """
        检测SSL/TLS配置
        
        Args:
            target: 目标IP
            port: 端口号
            
        Returns:
            SSL信息字典
        """
        try:
            # 创建SSL上下文
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            # 连接并获取证书
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port, ssl=context),
                timeout=5
            )
            
            # 获取SSL信息
            ssl_object = writer.get_extra_info('ssl_object')
            if ssl_object:
                version = ssl_object.version()
                cipher = ssl_object.cipher()
                
                writer.close()
                await writer.wait_closed()
                
                return {
                    'version': version,
                    'cipher': cipher[0] if cipher else None
                }
            
            writer.close()
            await writer.wait_closed()
            
        except Exception as e:
            logger.debug(f"SSL detection failed for {target}:{port}: {e}")
        
        return None
    
    def _parse_service_xml(self, xml_output: str) -> List[ServiceInfo]:
        """
        解析nmap服务检测XML输出
        
        Args:
            xml_output: XML字符串
            
        Returns:
            服务信息列表
        """
        services = []
        
        try:
            root = ET.fromstring(xml_output)
            
            for host in root.findall('.//host'):
                for port in host.findall('.//port'):
                    port_id = int(port.get('portid'))
                    protocol = port.get('protocol', 'tcp')
                    
                    # 获取服务信息
                    service_elem = port.find('service')
                    if service_elem is not None:
                        service_name = service_elem.get('name', 'unknown')
                        product = service_elem.get('product', '')
                        version = service_elem.get('version', '')
                        extra_info = service_elem.get('extrainfo', '')
                        ostype = service_elem.get('ostype', '')
                        method = service_elem.get('method', '')
                        conf = service_elem.get('conf', '0')
                        
                        # 构建完整版本字符串
                        full_version = ' '.join(filter(None, [product, version]))
                        
                        # 获取CPE（Common Platform Enumeration）
                        cpe_elem = service_elem.find('cpe')
                        cpe = cpe_elem.text if cpe_elem is not None else None
                        
                        service_info = ServiceInfo(
                            port=port_id,
                            service_name=service_name,
                            version=full_version,
                            banner="",
                            product=product,
                            cpe=cpe,
                            extra_info={
                                'extrainfo': extra_info,
                                'ostype': ostype,
                                'method': method,
                                'confidence': int(conf)
                            }
                        )
                        
                        services.append(service_info)
                        logger.debug(f"Parsed service: {port_id}/{protocol} - {service_name} {full_version}")
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse service XML: {e}")
        except Exception as e:
            logger.error(f"Error parsing service output: {e}")
        
        return services
    
    async def identify_web_server(self, target: str, port: int) -> Optional[str]:
        """
        识别Web服务器类型
        
        Args:
            target: 目标IP
            port: 端口号
            
        Returns:
            Web服务器类型
        """
        try:
            # 发送HTTP请求
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port),
                timeout=5
            )
            
            writer.write(b'HEAD / HTTP/1.1\r\nHost: ' + target.encode() + b'\r\n\r\n')
            await writer.drain()
            
            response = await asyncio.wait_for(
                reader.read(4096),
                timeout=5
            )
            
            writer.close()
            await writer.wait_closed()
            
            # 解析响应头
            response_str = response.decode('utf-8', errors='ignore')
            
            # 查找Server头
            for line in response_str.split('\r\n'):
                if line.lower().startswith('server:'):
                    server = line.split(':', 1)[1].strip()
                    logger.info(f"Identified web server: {server}")
                    return server
            
        except Exception as e:
            logger.debug(f"Web server identification failed: {e}")
        
        return None


# 全局实例
_service_detector = None


def get_service_detector() -> ServiceDetector:
    """获取全局服务检测器实例"""
    global _service_detector
    if _service_detector is None:
        _service_detector = ServiceDetector()
    return _service_detector
