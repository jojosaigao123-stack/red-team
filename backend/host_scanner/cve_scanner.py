# -*- coding: utf-8 -*-
"""
CVE Scanner Module - CVE扫描模块
查询CVE数据库，匹配服务版本与CVE，评估漏洞严重程度
"""

import asyncio
import logging
import json
import re
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import aiohttp
from pathlib import Path

from .models import ServiceInfo, CVEInfo
from .config import CVE_DATABASE_URL, CVE_CACHE_DIR, CVE_CACHE_EXPIRY

logger = logging.getLogger(__name__)


class CVEScanner:
    """CVE扫描器"""
    
    def __init__(self):
        self.cache_dir = Path(CVE_CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.session = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """获取或创建HTTP会话"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close(self):
        """关闭HTTP会话"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def scan_cves(self, service: ServiceInfo) -> List[CVEInfo]:
        """
        扫描服务的CVE漏洞
        
        Args:
            service: 服务信息
            
        Returns:
            CVE信息列表
        """
        logger.info(f"Scanning CVEs for {service.service_name} {service.version}")
        
        cves = []
        
        # 方法0: 优先使用本地CVE数据库（不依赖网络）
        try:
            from .local_cve_db import query_local_cve
            local_cves = query_local_cve(service.service_name, service.version)
            if local_cves:
                logger.info(f"Found {len(local_cves)} CVEs in local database")
                cves.extend(local_cves)
                # 如果本地数据库有结果，直接返回，不查询网络
                return cves
        except Exception as e:
            logger.warning(f"Local CVE database query failed: {e}")
        
        # 方法1: 基于CPE查询（需要网络）
        if service.cpe:
            try:
                cves.extend(await self._query_by_cpe(service.cpe))
            except Exception as e:
                logger.warning(f"CPE query failed: {e}")
        
        # 方法2: 基于产品名和版本查询（需要网络）
        if service.product and service.version:
            try:
                cves.extend(await self._query_by_product(service.product, service.version))
            except Exception as e:
                logger.warning(f"Product query failed: {e}")
        
        # 方法3: 基于服务名查询（需要网络）
        if not cves and service.service_name:
            try:
                cves.extend(await self._query_by_service(service.service_name, service.version))
            except Exception as e:
                logger.warning(f"Service query failed: {e}")
        
        # 去重
        unique_cves = self._deduplicate_cves(cves)
        
        # 检查exploit可用性
        for cve in unique_cves:
            try:
                cve.exploits_available = await self._check_exploit_availability(cve.cve_id)
                if cve.exploits_available:
                    cve.exploit_links = await self._find_exploit_links(cve.cve_id)
            except Exception as e:
                logger.warning(f"Exploit check failed for {cve.cve_id}: {e}")
        
        logger.info(f"Found {len(unique_cves)} CVEs for {service.service_name}")
        return unique_cves
    
    async def _query_by_cpe(self, cpe: str) -> List[CVEInfo]:
        """
        通过CPE查询CVE
        
        Args:
            cpe: Common Platform Enumeration
            
        Returns:
            CVE列表
        """
        logger.debug(f"Querying CVEs by CPE: {cpe}")
        
        # 检查缓存
        cache_file = self.cache_dir / f"cpe_{cpe.replace(':', '_').replace('/', '_')}.json"
        if cache_file.exists():
            cache_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
            if cache_age.total_seconds() < CVE_CACHE_EXPIRY:
                try:
                    with open(cache_file, 'r', encoding='utf-8') as f:
                        cached_data = json.load(f)
                    logger.debug(f"Using cached CVE data for {cpe}")
                    return [CVEInfo(**cve) for cve in cached_data]
                except Exception as e:
                    logger.warning(f"Failed to load cache: {e}")
        
        # 查询NVD API
        try:
            session = await self._get_session()
            params = {
                'cpeName': cpe,
                'resultsPerPage': 100
            }
            
            async with session.get(CVE_DATABASE_URL, params=params, timeout=30) as response:
                if response.status == 200:
                    data = await response.json()
                    cves = self._parse_nvd_response(data)
                    
                    # 缓存结果
                    try:
                        with open(cache_file, 'w', encoding='utf-8') as f:
                            json.dump([cve.__dict__ for cve in cves], f, ensure_ascii=False, indent=2)
                    except Exception as e:
                        logger.warning(f"Failed to cache CVE data: {e}")
                    
                    return cves
                else:
                    logger.warning(f"NVD API returned status {response.status}")
        except asyncio.TimeoutError:
            logger.error("NVD API timeout")
        except Exception as e:
            logger.error(f"Error querying NVD API: {e}")
        
        return []
    
    async def _query_by_product(self, product: str, version: str) -> List[CVEInfo]:
        """
        通过产品名和版本查询CVE
        
        Args:
            product: 产品名
            version: 版本号
            
        Returns:
            CVE列表
        """
        logger.debug(f"Querying CVEs for {product} {version}")
        
        # 构建搜索关键词
        keyword = f"{product} {version}".lower()
        
        try:
            session = await self._get_session()
            params = {
                'keywordSearch': keyword,
                'resultsPerPage': 50
            }
            
            async with session.get(CVE_DATABASE_URL, params=params, timeout=30) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_nvd_response(data)
        except Exception as e:
            logger.error(f"Error querying by product: {e}")
        
        return []
    
    async def _query_by_service(self, service_name: str, version: str) -> List[CVEInfo]:
        """
        通过服务名查询CVE
        
        Args:
            service_name: 服务名
            version: 版本号
            
        Returns:
            CVE列表
        """
        logger.debug(f"Querying CVEs for service {service_name}")
        
        # 服务名映射到产品名
        service_product_map = {
            'ssh': 'openssh',
            'http': 'apache',
            'https': 'apache',
            'mysql': 'mysql',
            'postgresql': 'postgresql',
            'ftp': 'vsftpd',
            'smtp': 'postfix',
            'dns': 'bind',
        }
        
        product = service_product_map.get(service_name.lower(), service_name)
        return await self._query_by_product(product, version)
    
    def _parse_nvd_response(self, data: Dict) -> List[CVEInfo]:
        """
        解析NVD API响应
        
        Args:
            data: API响应数据
            
        Returns:
            CVE列表
        """
        cves = []
        
        try:
            vulnerabilities = data.get('vulnerabilities', [])
            
            for vuln in vulnerabilities:
                cve_data = vuln.get('cve', {})
                cve_id = cve_data.get('id', '')
                
                # 获取CVSS评分
                metrics = cve_data.get('metrics', {})
                cvss_score = 0.0
                severity = 'unknown'
                
                # 优先使用CVSS v3
                if 'cvssMetricV31' in metrics:
                    cvss_v3 = metrics['cvssMetricV31'][0]['cvssData']
                    cvss_score = cvss_v3.get('baseScore', 0.0)
                    severity = cvss_v3.get('baseSeverity', 'unknown').lower()
                elif 'cvssMetricV30' in metrics:
                    cvss_v3 = metrics['cvssMetricV30'][0]['cvssData']
                    cvss_score = cvss_v3.get('baseScore', 0.0)
                    severity = cvss_v3.get('baseSeverity', 'unknown').lower()
                elif 'cvssMetricV2' in metrics:
                    cvss_v2 = metrics['cvssMetricV2'][0]['cvssData']
                    cvss_score = cvss_v2.get('baseScore', 0.0)
                    severity = self._cvss_v2_to_severity(cvss_score)
                
                # 获取描述
                descriptions = cve_data.get('descriptions', [])
                description = ''
                for desc in descriptions:
                    if desc.get('lang') == 'en':
                        description = desc.get('value', '')
                        break
                
                # 获取发布日期
                published_date = cve_data.get('published', '')
                
                # 获取受影响的版本
                affected_versions = []
                configurations = cve_data.get('configurations', [])
                for config in configurations:
                    for node in config.get('nodes', []):
                        for cpe_match in node.get('cpeMatch', []):
                            if cpe_match.get('vulnerable'):
                                version_start = cpe_match.get('versionStartIncluding', '')
                                version_end = cpe_match.get('versionEndIncluding', '')
                                if version_start or version_end:
                                    affected_versions.append(f"{version_start}-{version_end}")
                
                cve_info = CVEInfo(
                    cve_id=cve_id,
                    cvss_score=cvss_score,
                    severity=severity,
                    description=description[:500],  # 限制长度
                    published_date=published_date,
                    affected_versions=affected_versions,
                    exploits_available=False,
                    exploit_links=[]
                )
                
                cves.append(cve_info)
                
        except Exception as e:
            logger.error(f"Error parsing NVD response: {e}")
        
        return cves
    
    def _cvss_v2_to_severity(self, score: float) -> str:
        """将CVSS v2分数转换为严重程度"""
        if score >= 7.0:
            return 'high'
        elif score >= 4.0:
            return 'medium'
        else:
            return 'low'
    
    def _deduplicate_cves(self, cves: List[CVEInfo]) -> List[CVEInfo]:
        """去重CVE列表"""
        seen = set()
        unique = []
        for cve in cves:
            if cve.cve_id not in seen:
                seen.add(cve.cve_id)
                unique.append(cve)
        return unique
    
    async def _check_exploit_availability(self, cve_id: str) -> bool:
        """
        检查exploit是否可用
        
        Args:
            cve_id: CVE ID
            
        Returns:
            是否有可用exploit
        """
        # 简单实现：检查常见exploit数据库
        # 实际应该查询Exploit-DB, Metasploit等
        
        # 这里使用启发式规则
        # 高危CVE更可能有exploit
        return False  # 默认返回False，实际需要查询数据库
    
    async def _find_exploit_links(self, cve_id: str) -> List[str]:
        """
        查找exploit链接
        
        Args:
            cve_id: CVE ID
            
        Returns:
            Exploit链接列表
        """
        links = []
        
        # Exploit-DB
        links.append(f"https://www.exploit-db.com/search?cve={cve_id}")
        
        # GitHub
        links.append(f"https://github.com/search?q={cve_id}&type=repositories")
        
        # Metasploit
        links.append(f"https://www.rapid7.com/db/?q={cve_id}")
        
        return links
    
    async def search_exploits(self, cve_id: str) -> List[Dict]:
        """
        搜索CVE的exploit
        
        Args:
            cve_id: CVE ID
            
        Returns:
            Exploit信息列表
        """
        logger.info(f"Searching exploits for {cve_id}")
        
        exploits = []
        
        # 这里应该查询Exploit-DB API
        # 简化实现，返回链接
        exploits.append({
            'name': f'{cve_id} Exploit',
            'url': f'https://www.exploit-db.com/search?cve={cve_id}',
            'type': 'exploit-db'
        })
        
        return exploits
    
    def calculate_risk_score(self, cves: List[CVEInfo]) -> float:
        """
        计算整体风险评分
        
        Args:
            cves: CVE列表
            
        Returns:
            风险评分 (0-10)
        """
        if not cves:
            return 0.0
        
        # 基于CVSS分数和exploit可用性计算
        total_score = 0.0
        for cve in cves:
            score = cve.cvss_score
            
            # 如果有exploit，增加权重
            if cve.exploits_available:
                score *= 1.5
            
            total_score += score
        
        # 取平均值，但不超过10
        avg_score = total_score / len(cves)
        return min(avg_score, 10.0)


# 全局实例
_cve_scanner = None


def get_cve_scanner() -> CVEScanner:
    """获取全局CVE扫描器实例"""
    global _cve_scanner
    if _cve_scanner is None:
        _cve_scanner = CVEScanner()
    return _cve_scanner
