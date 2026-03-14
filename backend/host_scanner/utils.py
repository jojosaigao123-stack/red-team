# -*- coding: utf-8 -*-
"""
工具函数
提供通用的辅助功能
"""

import re
import ipaddress
import socket
import asyncio
import hashlib
from typing import List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def parse_target(target: str) -> List[str]:
    """
    解析目标输入，支持多种格式
    
    支持格式:
    - 单个IP: 10.10.10.1
    - IP范围: 10.10.10.1-10
    - CIDR: 10.10.10.0/24
    - 域名: example.com
    - 多个目标: 10.10.10.1,10.10.10.2
    
    Args:
        target: 目标字符串
        
    Returns:
        IP地址列表
    """
    targets = []
    
    # 处理逗号分隔的多个目标
    if ',' in target:
        for t in target.split(','):
            targets.extend(parse_target(t.strip()))
        return targets
    
    # 处理CIDR格式
    if '/' in target:
        try:
            network = ipaddress.ip_network(target, strict=False)
            targets = [str(ip) for ip in network.hosts()]
            logger.info(f"Parsed CIDR {target}: {len(targets)} hosts")
            return targets
        except ValueError as e:
            logger.error(f"Invalid CIDR format: {target} - {e}")
            return []
    
    # 处理IP范围 (10.10.10.1-10)
    if '-' in target and not target.count('-') > 1:
        try:
            base, end = target.rsplit('-', 1)
            # 检查是否是IP范围
            if '.' in base:
                base_parts = base.split('.')
                if len(base_parts) == 4:
                    start_ip = int(base_parts[-1])
                    end_ip = int(end)
                    base_prefix = '.'.join(base_parts[:-1])
                    
                    for i in range(start_ip, end_ip + 1):
                        targets.append(f"{base_prefix}.{i}")
                    
                    logger.info(f"Parsed IP range {target}: {len(targets)} hosts")
                    return targets
        except (ValueError, IndexError) as e:
            logger.error(f"Invalid IP range format: {target} - {e}")
    
    # 处理单个IP或域名
    try:
        # 尝试作为IP地址解析
        ipaddress.ip_address(target)
        targets.append(target)
        logger.info(f"Parsed single IP: {target}")
    except ValueError:
        # 可能是域名，尝试解析
        try:
            ip = socket.gethostbyname(target)
            targets.append(ip)
            logger.info(f"Resolved domain {target} to {ip}")
        except socket.gaierror as e:
            logger.error(f"Failed to resolve domain {target}: {e}")
    
    return targets


def is_valid_ip(ip: str) -> bool:
    """检查是否是有效的IP地址"""
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False


def is_valid_port(port: int) -> bool:
    """检查是否是有效的端口号"""
    return 1 <= port <= 65535


def parse_port_range(port_range: str) -> List[int]:
    """
    解析端口范围
    
    支持格式:
    - 单个端口: 80
    - 端口范围: 1-1000
    - 端口列表: 80,443,8080
    - 混合: 80,443,8000-8100
    
    Args:
        port_range: 端口范围字符串
        
    Returns:
        端口号列表
    """
    ports = set()
    
    for part in port_range.split(','):
        part = part.strip()
        
        if '-' in part:
            # 端口范围
            try:
                start, end = map(int, part.split('-'))
                if is_valid_port(start) and is_valid_port(end):
                    ports.update(range(start, end + 1))
            except ValueError:
                logger.warning(f"Invalid port range: {part}")
        else:
            # 单个端口
            try:
                port = int(part)
                if is_valid_port(port):
                    ports.add(port)
            except ValueError:
                logger.warning(f"Invalid port: {part}")
    
    return sorted(list(ports))


def calculate_risk_score(cves: List) -> float:
    """
    计算风险评分
    
    基于CVE的CVSS评分和数量计算整体风险
    
    Args:
        cves: CVE列表
        
    Returns:
        风险评分 (0-100)
    """
    if not cves:
        return 0.0
    
    # 按严重程度加权
    weights = {
        'critical': 10.0,
        'high': 7.0,
        'medium': 4.0,
        'low': 2.0,
    }
    
    total_score = 0.0
    for cve in cves:
        severity = getattr(cve, 'severity', 'low')
        weight = weights.get(severity, 1.0)
        cvss = getattr(cve, 'cvss_score', 0.0)
        total_score += cvss * weight
    
    # 归一化到0-100
    max_possible = len(cves) * 10.0 * 10.0  # 最大可能分数
    risk_score = min(100.0, (total_score / max_possible) * 100) if max_possible > 0 else 0.0
    
    return round(risk_score, 2)


def generate_scan_id() -> str:
    """生成唯一的扫描ID"""
    timestamp = datetime.now().isoformat()
    hash_input = f"{timestamp}{id(object())}".encode()
    return hashlib.md5(hash_input).hexdigest()[:16]


def format_duration(seconds: float) -> str:
    """格式化时长"""
    if seconds < 60:
        return f"{seconds:.1f}秒"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}分钟"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}小时"


def format_size(bytes: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.1f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.1f} TB"


async def check_host_alive(ip: str, timeout: int = 2) -> bool:
    """
    检查主机是否在线
    
    Args:
        ip: IP地址
        timeout: 超时时间（秒）
        
    Returns:
        主机是否在线
    """
    try:
        # 方法1：使用ping（最可靠）
        import platform
        import subprocess
        
        try:
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
            timeout_value = str(timeout * 1000) if platform.system().lower() == 'windows' else str(timeout)
            
            command = ['ping', param, '1', timeout_param, timeout_value, ip]
            
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout + 1
            )
            
            if result.returncode == 0:
                logger.info(f"Host {ip} is alive (ping successful)")
                return True
        except Exception as ping_error:
            logger.debug(f"Ping failed for {ip}: {ping_error}")
        
        # 方法2：尝试连接常见端口（作为备用）
        # 增加更多端口，包括HTB常见端口
        common_ports = [
            80, 443, 22, 21, 25, 3389,  # 标准端口
            8080, 8443, 8888, 3000, 5000, 5001,  # 常见Web端口
            1337, 31337, 9999, 10000,  # HTB常见端口
            135, 139, 445,  # Windows端口
            3306, 5432, 27017, 6379  # 数据库端口
        ]
        
        for port in common_ports:
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=timeout
                )
                writer.close()
                await writer.wait_closed()
                logger.info(f"Host {ip} is alive (port {port} open)")
                return True
            except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
                continue
        
        # 如果ping失败且所有端口都关闭，仍然返回True
        # 因为主机可能在线但防火墙阻止了所有探测（HTB常见情况）
        logger.warning(f"Host {ip} may be behind firewall, assuming alive for scanning")
        return True  # ⚠️ 改为默认返回True，让扫描继续
        
    except Exception as e:
        logger.error(f"Error checking host {ip}: {e}")
        return True  # ⚠️ 出错时也返回True，继续扫描


def extract_version(banner: str) -> Optional[str]:
    """
    从banner中提取版本号
    
    Args:
        banner: 服务banner
        
    Returns:
        版本号或None
    """
    # 常见版本号模式
    patterns = [
        r'(\d+\.\d+\.\d+)',  # x.y.z
        r'(\d+\.\d+)',  # x.y
        r'v(\d+\.\d+\.\d+)',  # vx.y.z
        r'version\s+(\d+\.\d+)',  # version x.y
    ]
    
    for pattern in patterns:
        match = re.search(pattern, banner, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


def is_sensitive_file(filename: str) -> bool:
    """
    检查是否是敏感文件
    
    Args:
        filename: 文件名
        
    Returns:
        是否敏感
    """
    from .config import SENSITIVE_FILE_PATTERNS
    
    filename_lower = filename.lower()
    
    for pattern in SENSITIVE_FILE_PATTERNS:
        if re.search(pattern, filename_lower):
            return True
    
    return False


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除不安全字符
    
    Args:
        filename: 原始文件名
        
    Returns:
        清理后的文件名
    """
    # 移除路径分隔符和特殊字符
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # 限制长度
    if len(filename) > 255:
        filename = filename[:255]
    return filename


def get_severity_color(severity: str) -> str:
    """获取严重程度对应的颜色"""
    colors = {
        'critical': '#dc2626',  # red-600
        'high': '#ea580c',  # orange-600
        'medium': '#f59e0b',  # amber-500
        'low': '#3b82f6',  # blue-500
        'info': '#6b7280',  # gray-500
    }
    return colors.get(severity.lower(), '#6b7280')


def truncate_string(s: str, max_length: int = 100) -> str:
    """截断字符串"""
    if len(s) <= max_length:
        return s
    return s[:max_length - 3] + '...'


class RateLimiter:
    """速率限制器"""
    
    def __init__(self, rate: int, per: float = 1.0):
        """
        Args:
            rate: 允许的操作次数
            per: 时间窗口（秒）
        """
        self.rate = rate
        self.per = per
        self.allowance = rate
        self.last_check = datetime.now()
    
    async def acquire(self):
        """获取许可"""
        current = datetime.now()
        time_passed = (current - self.last_check).total_seconds()
        self.last_check = current
        
        self.allowance += time_passed * (self.rate / self.per)
        if self.allowance > self.rate:
            self.allowance = self.rate
        
        if self.allowance < 1.0:
            sleep_time = (1.0 - self.allowance) * (self.per / self.rate)
            await asyncio.sleep(sleep_time)
            self.allowance = 0.0
        else:
            self.allowance -= 1.0


# 日志配置
def setup_logging(level: str = 'INFO'):
    """配置日志"""
    from .config import LOG_FORMAT, LOG_DIR
    
    # 创建日志目录
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    # 配置根日志记录器
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler(LOG_DIR / 'host_scanner.log'),
            logging.StreamHandler()
        ]
    )
