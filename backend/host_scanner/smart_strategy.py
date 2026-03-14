# -*- coding: utf-8 -*-
"""
Smart Strategy Module - 智能策略模块
"""

import asyncio
import logging
from typing import Optional
import aiohttp

from .models import ScanConfig

logger = logging.getLogger(__name__)


class SmartStrategy:
    """智能策略模块"""
    
    def __init__(self):
        self.waf_signatures = {
            'Cloudflare': ['cf-ray', 'cloudflare'],
            'AWS WAF': ['x-amzn'],
            'Akamai': ['akamai'],
        }
    
    async def detect_waf(self, target: str) -> Optional[str]:
        """检测WAF"""
        logger.info(f"Detecting WAF for {target}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"http://{target}", timeout=5, ssl=False) as response:
                    headers = response.headers
                    
                    for waf_name, signatures in self.waf_signatures.items():
                        for sig in signatures:
                            if any(sig.lower() in str(v).lower() for v in headers.values()):
                                logger.warning(f"Detected WAF: {waf_name}")
                                return waf_name
        except:
            pass
        
        return None
    
    async def adjust_scan_strategy(self, target: str, waf: str) -> ScanConfig:
        """调整扫描策略"""
        logger.info(f"Adjusting strategy for WAF: {waf}")
        
        config = ScanConfig()
        
        if waf:
            # 降低扫描速率
            config.scan_rate = 100
            config.timeout = 60
            config.use_stealth = True
            logger.info("Adjusted to stealth mode")
        
        return config


_smart_strategy = None

def get_smart_strategy():
    global _smart_strategy
    if _smart_strategy is None:
        _smart_strategy = SmartStrategy()
    return _smart_strategy
