"""
HTB Host Scanner - 专业主机渗透测试系统
用于HackTheBox等CTF平台的自动化渗透测试
"""

__version__ = "1.0.0"
__author__ = "Red Team"

from .orchestrator import HostScannerOrchestrator, get_orchestrator
from .port_scanner import PortScanner, get_port_scanner
from .service_detector import ServiceDetector, get_service_detector
from .os_detector import OSDetector, get_os_detector
from .cve_scanner import CVEScanner, get_cve_scanner
from .web_scanner import WebScanner, get_web_scanner
from .models import (
    ScanConfig,
    ScanResult,
    ScanStatus,
    ScanPhase,
    ScanMode,
    OpenPort,
    ServiceInfo,
    OSInfo,
    CVEInfo,
    ScanProgress
)

__all__ = [
    "HostScannerOrchestrator",
    "get_orchestrator",
    "PortScanner",
    "get_port_scanner",
    "ServiceDetector",
    "get_service_detector",
    "OSDetector",
    "get_os_detector",
    "CVEScanner",
    "get_cve_scanner",
    "WebScanner",
    "get_web_scanner",
    "ScanConfig",
    "ScanResult",
    "ScanStatus",
    "ScanPhase",
    "ScanMode",
    "OpenPort",
    "ServiceInfo",
    "OSInfo",
    "CVEInfo",
    "ScanProgress",
]
