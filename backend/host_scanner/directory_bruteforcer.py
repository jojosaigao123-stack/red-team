# -*- coding: utf-8 -*-
"""
Directory Bruteforcer - 目录爆破器（增强版）
"""

import asyncio
import logging
from typing import List
import aiohttp

from .models import Directory

# 导入增强字典
try:
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from enhanced_dictionaries import get_directories, get_files
    ENHANCED_DICT_AVAILABLE = True
except ImportError:
    ENHANCED_DICT_AVAILABLE = False

logger = logging.getLogger(__name__)


class DirectoryBruteforcer:
    """目录爆破器（增强版）"""
    
    def __init__(self):
        # 使用增强字典（如果可用）
        if ENHANCED_DICT_AVAILABLE:
            self.common_paths = get_directories()  # 385个目录
            self.sensitive_files = get_files()  # 103个敏感文件
            logger.info(f"使用增强字典: {len(self.common_paths)}个目录, {len(self.sensitive_files)}个文件")
        else:
            # 降级到基础字典
            self.common_paths = [
                '/admin', '/login', '/dashboard', '/api', '/backup',
                '/config', '/uploads', '/.git', '/.env', '/phpinfo.php',
                '/manager', '/console', '/system', '/test', '/dev',
                '/swagger', '/swagger-ui', '/docs', '/api-docs',
                '/actuator', '/actuator/health', '/druid', '/nacos',
            ]
            self.sensitive_files = [
                '.env', '.git/config', 'web.config', 'config.php',
                'backup.sql', 'database.sql', 'phpinfo.php',
            ]
            logger.warning("增强字典不可用，使用基础字典")
    
    async def bruteforce_directories(self, url: str, max_paths: int = 100) -> List[Directory]:
        """
        爆破目录
        
        Args:
            url: 目标URL
            max_paths: 最大检测路径数（默认100，避免过度请求）
        """
        logger.info(f"开始目录爆破: {url} (最多检测{max_paths}个路径)")
        directories = []
        
        # 限制路径数量
        paths_to_check = self.common_paths[:max_paths]
        
        async with aiohttp.ClientSession() as session:
            tasks = [self._check_path(session, url, path) for path in paths_to_check]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Directory) and result.status_code < 400:
                    directories.append(result)
                    logger.info(f"发现目录: {result.path} (状态码: {result.status_code})")
        
        logger.info(f"目录爆破完成，发现 {len(directories)} 个可访问路径")
        return directories
    
    async def check_sensitive_files(self, url: str, max_files: int = 50) -> List[Directory]:
        """
        检查敏感文件
        
        Args:
            url: 目标URL
            max_files: 最大检测文件数（默认50）
        """
        logger.info(f"开始敏感文件检测: {url} (最多检测{max_files}个文件)")
        found_files = []
        
        # 限制文件数量
        files_to_check = self.sensitive_files[:max_files]
        
        async with aiohttp.ClientSession() as session:
            tasks = [self._check_path(session, url, '/' + file) for file in files_to_check]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Directory) and result.status_code < 400:
                    found_files.append(result)
                    logger.warning(f"发现敏感文件: {result.path} (状态码: {result.status_code})")
        
        logger.info(f"敏感文件检测完成，发现 {len(found_files)} 个敏感文件")
        return found_files
    
    async def _check_path(self, session, url, path):
        """检查路径"""
        try:
            full_url = url.rstrip('/') + path
            async with session.get(full_url, timeout=5, ssl=False, allow_redirects=False) as response:
                # 判断是否为敏感路径
                is_sensitive = any(s in path.lower() for s in [
                    '.git', '.env', '.svn', 'config', 'backup', 'admin', 
                    'manager', 'console', 'phpinfo', '.sql', '.bak'
                ])
                
                return Directory(
                    path=path,
                    status_code=response.status,
                    size=len(await response.read()),
                    is_sensitive=is_sensitive
                )
        except asyncio.TimeoutError:
            return Directory(path=path, status_code=0)
        except Exception as e:
            logger.debug(f"检查路径失败 {path}: {str(e)}")
            return Directory(path=path, status_code=0)


_directory_bruteforcer = None

def get_directory_bruteforcer():
    global _directory_bruteforcer
    if _directory_bruteforcer is None:
        _directory_bruteforcer = DirectoryBruteforcer()
    return _directory_bruteforcer
