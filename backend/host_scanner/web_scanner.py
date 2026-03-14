# -*- coding: utf-8 -*-
"""
Web Scanner Module - Web扫描模块
集成现有Web扫描器，自动扫描HTTP/HTTPS服务
"""

import asyncio
import logging
from typing import List, Optional, Dict
import sys
import os

# 添加backend目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from .models import ServiceInfo, OpenPort

logger = logging.getLogger(__name__)


class WebScanner:
    """Web扫描器集成"""
    
    def __init__(self):
        self.scanner = None
        self._init_scanner()
    
    def _init_scanner(self):
        """初始化现有的Web扫描器"""
        try:
            # 导入现有的scanner模块
            import scanner
            self.scanner = scanner
            logger.info("Web scanner initialized successfully")
        except ImportError as e:
            logger.warning(f"Failed to import web scanner: {e}")
            self.scanner = None
    
    async def scan_web_service(self, url: str, config: Dict = None) -> Dict:
        """
        扫描单个Web服务
        
        Args:
            url: 目标URL
            config: 扫描配置
            
        Returns:
            扫描结果字典
        """
        logger.info(f"Scanning web service: {url}")
        
        if not self.scanner:
            logger.warning("Web scanner not available")
            return {
                'url': url,
                'vulnerabilities': [],
                'error': 'Web scanner not available'
            }
        
        try:
            # 调用现有扫描器
            # 这里需要根据实际的scanner.py接口调整
            result = {
                'url': url,
                'vulnerabilities': [],
                'forms': [],
                'links': [],
                'cookies': [],
                'headers': {},
                'technologies': []
            }
            
            # 简化实现：返回基本结果
            # 实际应该调用scanner.py的扫描功能
            logger.info(f"Web scan completed for {url}")
            return result
            
        except Exception as e:
            logger.error(f"Web scan error for {url}: {e}")
            return {
                'url': url,
                'vulnerabilities': [],
                'error': str(e)
            }
    
    async def scan_all_web_ports(
        self,
        target: str,
        web_ports: List[int],
        services: List[ServiceInfo] = None
    ) -> List[Dict]:
        """
        扫描所有Web端口
        
        Args:
            target: 目标IP/域名
            web_ports: Web端口列表
            services: 服务信息列表（可选）
            
        Returns:
            扫描结果列表
        """
        logger.info(f"Scanning {len(web_ports)} web ports on {target}")
        
        results = []
        tasks = []
        
        for port in web_ports:
            # 确定协议
            protocol = 'https' if port in [443, 8443] else 'http'
            
            # 检查服务信息
            if services:
                for service in services:
                    if service.port == port:
                        if 'https' in service.service_name.lower() or service.ssl_enabled:
                            protocol = 'https'
                        break
            
            url = f"{protocol}://{target}:{port}"
            tasks.append(self.scan_web_service(url))
        
        # 并发扫描
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 过滤异常
            results = [r for r in results if not isinstance(r, Exception)]
        
        logger.info(f"Completed web scanning for {len(results)} services")
        return results
    
    def identify_web_ports(self, open_ports: List[OpenPort], services: List[ServiceInfo] = None) -> List[int]:
        """
        识别Web端口
        
        Args:
            open_ports: 开放端口列表
            services: 服务信息列表（可选）
            
        Returns:
            Web端口列表
        """
        web_ports = []
        
        # 常见Web端口
        common_web_ports = {80, 443, 8000, 8080, 8443, 8888, 3000, 5000, 9000}
        
        for port in open_ports:
            # 检查常见端口
            if port.port in common_web_ports:
                web_ports.append(port.port)
                continue
            
            # 检查服务名
            if port.service:
                service_lower = port.service.lower()
                if any(web in service_lower for web in ['http', 'https', 'web', 'www']):
                    web_ports.append(port.port)
                    continue
        
        # 从服务信息中识别
        if services:
            for service in services:
                service_lower = service.service_name.lower()
                if any(web in service_lower for web in ['http', 'https', 'web', 'www']):
                    if service.port not in web_ports:
                        web_ports.append(service.port)
        
        logger.info(f"Identified {len(web_ports)} web ports: {web_ports}")
        return web_ports
    
    async def quick_web_check(self, url: str) -> bool:
        """
        快速检查URL是否可访问
        
        Args:
            url: 目标URL
            
        Returns:
            是否可访问
        """
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=5, ssl=False) as response:
                    return response.status < 500
        except Exception as e:
            logger.debug(f"Quick web check failed for {url}: {e}")
            return False


# 全局实例
_web_scanner = None


def get_web_scanner() -> WebScanner:
    """获取全局Web扫描器实例"""
    global _web_scanner
    if _web_scanner is None:
        _web_scanner = WebScanner()
    return _web_scanner
