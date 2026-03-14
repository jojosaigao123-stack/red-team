# -*- coding: utf-8 -*-
"""
数据模型定义
定义所有扫描相关的数据结构
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class ScanMode(str, Enum):
    """扫描模式"""
    QUICK = "quick"  # 快速扫描 (TOP 100端口)
    STANDARD = "standard"  # 标准扫描 (TOP 1000端口)
    FULL = "full"  # 完整扫描 (1-65535端口)
    STEALTH = "stealth"  # 隐蔽扫描
    HTB = "htb"  # HTB模式


class ScanStatus(str, Enum):
    """扫描状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"


class ScanPhase(str, Enum):
    """扫描阶段"""
    INIT = "init"
    HOST_DISCOVERY = "host_discovery"
    PORT_SCAN = "port_scan"
    SERVICE_DETECTION = "service_detection"
    OS_DETECTION = "os_detection"
    CVE_SCAN = "cve_scan"
    WEB_SCAN = "web_scan"
    SUBDOMAIN_ENUM = "subdomain_enum"
    DIRECTORY_BRUTE = "directory_brute"
    CREDENTIAL_TEST = "credential_test"
    EXPLOIT = "exploit"
    REPORT_GEN = "report_gen"
    COMPLETE = "complete"


@dataclass
class ScanConfig:
    """扫描配置"""
    scan_mode: ScanMode = ScanMode.STANDARD
    port_range: str = "1-1000"  # 端口范围
    
    # 功能开关
    enable_service_detection: bool = True
    enable_os_detection: bool = True
    enable_cve_scan: bool = True
    enable_web_scan: bool = True
    enable_subdomain_enum: bool = False
    enable_directory_brute: bool = False
    enable_credential_test: bool = False
    enable_exploit: bool = False
    
    # 性能参数
    scan_rate: int = 1000  # packets per second
    timeout: int = 30  # seconds
    max_retries: int = 3
    concurrency: int = 10
    
    # 高级选项
    use_stealth: bool = False
    detect_waf: bool = True
    bypass_waf: bool = False


@dataclass
class OpenPort:
    """开放端口"""
    port: int
    protocol: str = "tcp"  # tcp, udp
    state: str = "open"  # open, closed, filtered
    service: Optional[str] = None
    reason: str = ""
    banner: str = ""  # 服务Banner信息


@dataclass
class ServiceInfo:
    """服务信息"""
    port: int
    service_name: str
    version: str = ""
    banner: str = ""
    ssl_enabled: bool = False
    ssl_version: Optional[str] = None
    cpe: Optional[str] = None  # Common Platform Enumeration
    product: Optional[str] = None
    extra_info: Dict = field(default_factory=dict)


@dataclass
class OSInfo:
    """操作系统信息"""
    os_family: str = ""  # Windows, Linux, Unix
    os_name: str = ""  # Ubuntu 20.04, Windows 10
    os_version: str = ""
    confidence: float = 0.0  # 0-100
    ttl: int = 0
    fingerprint: str = ""
    os_matches: List[Dict] = field(default_factory=list)


@dataclass
class CVEInfo:
    """CVE漏洞信息"""
    cve_id: str
    cvss_score: float
    severity: str  # critical, high, medium, low
    description: str
    published_date: str = ""
    affected_versions: List[str] = field(default_factory=list)
    exploits_available: bool = False
    exploit_links: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)


@dataclass
class Subdomain:
    """子域名"""
    subdomain: str
    ip_address: str = ""
    is_alive: bool = False
    status_code: int = 0


@dataclass
class Directory:
    """目录/文件"""
    path: str
    status_code: int
    size: int = 0
    is_sensitive: bool = False
    content_type: str = ""


@dataclass
class Credential:
    """凭证"""
    service: str
    username: str
    password: str
    port: int
    verified: bool = False


@dataclass
class ExploitResult:
    """Exploit执行结果"""
    exploit_name: str
    cve_id: str = ""
    success: bool = False
    output: str = ""
    shell_obtained: bool = False
    error: str = ""


@dataclass
class ScanProgress:
    """扫描进度"""
    scan_id: str
    phase: ScanPhase
    progress: float  # 0-100
    current_task: str = ""
    ports_scanned: int = 0
    total_ports: int = 0
    services_detected: int = 0
    vulnerabilities_found: int = 0
    estimated_time_remaining: int = 0  # seconds


@dataclass
class ScanResult:
    """扫描结果"""
    scan_id: str
    target: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: float = 0.0  # seconds
    status: ScanStatus = ScanStatus.PENDING
    
    # 主机信息
    host_status: str = "unknown"  # up, down, unknown
    hostname: Optional[str] = None
    
    # 扫描结果
    open_ports: List[OpenPort] = field(default_factory=list)
    services: List[ServiceInfo] = field(default_factory=list)
    os_info: Optional[OSInfo] = None
    cves: List[CVEInfo] = field(default_factory=list)
    web_vulnerabilities: List = field(default_factory=list)  # 来自Web扫描器
    subdomains: List[Subdomain] = field(default_factory=list)
    directories: List[Directory] = field(default_factory=list)
    credentials: List[Credential] = field(default_factory=list)
    exploits_executed: List[ExploitResult] = field(default_factory=list)
    
    # 统计信息
    total_ports_scanned: int = 0
    total_vulnerabilities: int = 0
    critical_vulnerabilities: int = 0
    high_vulnerabilities: int = 0
    medium_vulnerabilities: int = 0
    low_vulnerabilities: int = 0
    risk_score: float = 0.0  # 0-100
    
    # 错误信息
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    # 元数据
    scan_config: Optional[ScanConfig] = None
    waf_detected: Optional[str] = None
    ids_detected: bool = False


@dataclass
class HostScanEvent:
    """主机扫描事件（用于WebSocket推送）"""
    type: str  # progress, port_found, service_detected, vulnerability_found, etc.
    scan_id: str
    data: Dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
