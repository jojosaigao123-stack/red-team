#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
扫描历史管理器
持久化存储扫描结果
"""

import json
import logging
from typing import List, Optional, Dict
from datetime import datetime
from pathlib import Path

from .models import ScanResult, ScanStatus

logger = logging.getLogger(__name__)


class HistoryManager:
    """扫描历史管理器"""
    
    def __init__(self, history_dir: str = "data/scan_history"):
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.history_dir / "index.json"
        self._load_index()
    
    def _load_index(self):
        """加载索引文件"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    self.index = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load index: {e}")
                self.index = []
        else:
            self.index = []
    
    def _save_index(self):
        """保存索引文件"""
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.index, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
    
    def save_scan(self, scan_result: ScanResult):
        """
        保存扫描结果
        
        Args:
            scan_result: 扫描结果
        """
        try:
            # 转换为JSON可序列化的格式
            scan_data = self._serialize_scan_result(scan_result)
            
            # 保存到文件
            scan_file = self.history_dir / f"{scan_result.scan_id}.json"
            with open(scan_file, 'w', encoding='utf-8') as f:
                json.dump(scan_data, f, indent=2, ensure_ascii=False)
            
            # 更新索引
            index_entry = {
                'scan_id': scan_result.scan_id,
                'target': scan_result.target,
                'start_time': scan_result.start_time.isoformat() if scan_result.start_time else None,
                'end_time': scan_result.end_time.isoformat() if scan_result.end_time else None,
                'status': scan_result.status.value,
                'total_vulnerabilities': scan_result.total_vulnerabilities,
                'critical_vulnerabilities': scan_result.critical_vulnerabilities,
                'high_vulnerabilities': scan_result.high_vulnerabilities,
                'risk_score': scan_result.risk_score
            }
            
            # 检查是否已存在
            existing_index = next((i for i, item in enumerate(self.index) if item['scan_id'] == scan_result.scan_id), None)
            if existing_index is not None:
                self.index[existing_index] = index_entry
            else:
                self.index.insert(0, index_entry)  # 最新的在前面
            
            # 限制历史记录数量（保留最近100条）
            if len(self.index) > 100:
                # 删除旧文件
                old_entry = self.index.pop()
                old_file = self.history_dir / f"{old_entry['scan_id']}.json"
                if old_file.exists():
                    old_file.unlink()
            
            self._save_index()
            logger.info(f"Saved scan history: {scan_result.scan_id}")
            
        except Exception as e:
            logger.error(f"Failed to save scan history: {e}")
    
    def get_scan(self, scan_id: str) -> Optional[Dict]:
        """
        获取扫描结果
        
        Args:
            scan_id: 扫描ID
            
        Returns:
            扫描结果字典，如果不存在返回None
        """
        try:
            scan_file = self.history_dir / f"{scan_id}.json"
            if not scan_file.exists():
                return None
            
            with open(scan_file, 'r', encoding='utf-8') as f:
                return json.load(f)
                
        except Exception as e:
            logger.error(f"Failed to load scan {scan_id}: {e}")
            return None
    
    def get_recent_scans(self, limit: int = 20) -> List[Dict]:
        """
        获取最近的扫描记录
        
        Args:
            limit: 返回数量限制
            
        Returns:
            扫描记录列表
        """
        return self.index[:limit]
    
    def search_scans(self, target: Optional[str] = None, status: Optional[str] = None) -> List[Dict]:
        """
        搜索扫描记录
        
        Args:
            target: 目标过滤
            status: 状态过滤
            
        Returns:
            匹配的扫描记录列表
        """
        results = self.index.copy()
        
        if target:
            results = [s for s in results if target.lower() in s['target'].lower()]
        
        if status:
            results = [s for s in results if s['status'] == status]
        
        return results
    
    def delete_scan(self, scan_id: str) -> bool:
        """
        删除扫描记录
        
        Args:
            scan_id: 扫描ID
            
        Returns:
            是否成功删除
        """
        try:
            # 删除文件
            scan_file = self.history_dir / f"{scan_id}.json"
            if scan_file.exists():
                scan_file.unlink()
            
            # 从索引中删除
            self.index = [s for s in self.index if s['scan_id'] != scan_id]
            self._save_index()
            
            logger.info(f"Deleted scan history: {scan_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete scan {scan_id}: {e}")
            return False
    
    def _serialize_scan_result(self, scan_result: ScanResult) -> Dict:
        """将ScanResult转换为JSON可序列化的字典"""
        return {
            'scan_id': scan_result.scan_id,
            'target': scan_result.target,
            'start_time': scan_result.start_time.isoformat() if scan_result.start_time else None,
            'end_time': scan_result.end_time.isoformat() if scan_result.end_time else None,
            'duration': scan_result.duration,
            'status': scan_result.status.value,
            'host_status': scan_result.host_status,
            'hostname': scan_result.hostname,
            'open_ports': [
                {
                    'port': p.port,
                    'protocol': p.protocol,
                    'state': p.state,
                    'service': p.service
                }
                for p in scan_result.open_ports
            ],
            'services': [
                {
                    'port': s.port,
                    'service_name': s.service_name,
                    'version': s.version,
                    'banner': s.banner,
                    'ssl_enabled': s.ssl_enabled,
                    'ssl_version': s.ssl_version,
                    'cpe': s.cpe
                }
                for s in scan_result.services
            ],
            'os_info': {
                'os_family': scan_result.os_info.os_family,
                'os_name': scan_result.os_info.os_name,
                'os_version': scan_result.os_info.os_version,
                'confidence': scan_result.os_info.confidence,
                'ttl': scan_result.os_info.ttl
            } if scan_result.os_info else None,
            'cves': [
                {
                    'cve_id': cve.cve_id,
                    'severity': cve.severity,
                    'description': cve.description,
                    'cvss_score': cve.cvss_score,
                    'affected_versions': cve.affected_versions,
                    'exploits_available': cve.exploits_available,
                    'exploit_links': cve.exploit_links or []
                }
                for cve in scan_result.cves
            ],
            'subdomains': [
                {
                    'subdomain': sd.get('subdomain') if isinstance(sd, dict) else sd.subdomain,
                    'ip_address': sd.get('ip_address') if isinstance(sd, dict) else sd.ip_address,
                    'is_alive': sd.get('is_alive', False) if isinstance(sd, dict) else sd.is_alive,
                    'status_code': sd.get('status_code') if isinstance(sd, dict) else sd.status_code
                }
                for sd in scan_result.subdomains
            ],
            'directories': [
                {
                    'path': d.get('path') if isinstance(d, dict) else d.path,
                    'status_code': d.get('status_code') if isinstance(d, dict) else d.status_code,
                    'size': d.get('size') if isinstance(d, dict) else d.size,
                    'is_sensitive': d.get('is_sensitive', False) if isinstance(d, dict) else d.is_sensitive,
                    'content_type': d.get('content_type') if isinstance(d, dict) else d.content_type
                }
                for d in scan_result.directories
            ],
            'credentials': [
                {
                    'service': c.service,
                    'username': c.username,
                    'password': c.password,
                    'port': c.port,
                    'verified': c.verified
                }
                for c in scan_result.credentials
            ],
            'total_ports_scanned': scan_result.total_ports_scanned,
            'total_vulnerabilities': scan_result.total_vulnerabilities,
            'critical_vulnerabilities': scan_result.critical_vulnerabilities,
            'high_vulnerabilities': scan_result.high_vulnerabilities,
            'medium_vulnerabilities': scan_result.medium_vulnerabilities,
            'low_vulnerabilities': scan_result.low_vulnerabilities,
            'risk_score': scan_result.risk_score,
            'errors': scan_result.errors,
            'warnings': scan_result.warnings
        }


# 全局实例
_history_manager = None

def get_history_manager() -> HistoryManager:
    """获取历史管理器实例"""
    global _history_manager
    if _history_manager is None:
        _history_manager = HistoryManager()
    return _history_manager

