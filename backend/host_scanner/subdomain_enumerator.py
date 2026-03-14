# -*- coding: utf-8 -*-
"""
Subdomain Enumerator - 子域名枚举器
"""

import asyncio
import logging
from typing import List
import socket

from .models import Subdomain

logger = logging.getLogger(__name__)


class SubdomainEnumerator:
    """子域名枚举器"""
    
    def __init__(self):
        self.common_subdomains = [
            'www', 'mail', 'ftp', 'admin', 'api', 'dev', 'test', 'staging',
            'blog', 'shop', 'portal', 'vpn', 'remote', 'secure', 'login'
        ]
    
    async def enumerate_subdomains(self, domain: str) -> List[Subdomain]:
        """枚举子域名"""
        logger.info(f"Enumerating subdomains for {domain}")
        subdomains = []
        
        tasks = [self._check_subdomain(f"{sub}.{domain}") for sub in self.common_subdomains]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, Subdomain) and result.is_alive:
                subdomains.append(result)
        
        logger.info(f"Found {len(subdomains)} subdomains")
        return subdomains
    
    async def _check_subdomain(self, subdomain: str) -> Subdomain:
        """检查子域名"""
        try:
            ip = socket.gethostbyname(subdomain)
            return Subdomain(subdomain=subdomain, ip_address=ip, is_alive=True)
        except:
            return Subdomain(subdomain=subdomain, is_alive=False)


_subdomain_enumerator = None

def get_subdomain_enumerator():
    global _subdomain_enumerator
    if _subdomain_enumerator is None:
        _subdomain_enumerator = SubdomainEnumerator()
    return _subdomain_enumerator
