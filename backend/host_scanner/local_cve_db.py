#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
本地CVE数据库 - 不依赖网络
包含常见服务的已知CVE
"""

from typing import List, Dict
from .models import CVEInfo

# 本地CVE数据库 - 专业版（包含2020-2024年最新高危CVE）
LOCAL_CVE_DATABASE = {
    # Windows RPC
    "msrpc": [
        {"cve_id": "CVE-2022-26809", "severity": "critical", "cvss_score": 9.8, "description": "Microsoft Windows RPC Runtime Remote Code Execution Vulnerability", "affected_versions": ["Windows 10", "Windows 11", "Windows Server"], "exploits_available": True},
        {"cve_id": "CVE-2022-26923", "severity": "high", "cvss_score": 8.8, "description": "Active Directory Domain Services Elevation of Privilege Vulnerability", "affected_versions": ["Windows Server 2008-2022"], "exploits_available": True},
    ],
    
    # SMB/Microsoft-DS
    "microsoft-ds": [
        {"cve_id": "CVE-2020-0796", "severity": "critical", "cvss_score": 10.0, "description": "SMBv3 Client/Server Remote Code Execution Vulnerability (SMBGhost)", "affected_versions": ["Windows 10 1903", "Windows 10 1909", "Windows Server 1903", "Windows Server 1909"], "exploits_available": True},
        {"cve_id": "CVE-2017-0143", "severity": "critical", "cvss_score": 8.1, "description": "Windows SMB Remote Code Execution Vulnerability (EternalBlue)", "affected_versions": ["Windows XP", "Windows 7", "Windows 8", "Windows Server 2003-2012"], "exploits_available": True},
        {"cve_id": "CVE-2017-0144", "severity": "critical", "cvss_score": 8.1, "description": "Windows SMB Remote Code Execution Vulnerability (EternalBlue variant)", "affected_versions": ["Windows Vista-10", "Windows Server 2008-2016"], "exploits_available": True},
        {"cve_id": "CVE-2020-1206", "severity": "high", "cvss_score": 7.5, "description": "Windows SMBv3 Client/Server Information Disclosure Vulnerability", "affected_versions": ["Windows 10", "Windows Server 2016-2019"], "exploits_available": False},
    ],
    
    # HTTP/Web服务器 - Apache
    "http": [
        {"cve_id": "CVE-2021-41773", "severity": "critical", "cvss_score": 9.8, "description": "Apache HTTP Server 2.4.49 Path Traversal and RCE", "affected_versions": ["Apache 2.4.49"], "exploits_available": True},
        {"cve_id": "CVE-2021-42013", "severity": "critical", "cvss_score": 9.8, "description": "Apache HTTP Server 2.4.50 Path Traversal and RCE", "affected_versions": ["Apache 2.4.50"], "exploits_available": True},
        {"cve_id": "CVE-2022-31813", "severity": "high", "cvss_score": 7.5, "description": "Apache HTTP Server mod_proxy X-Forwarded-For Dropped by Hop-by-hop Mechanism", "affected_versions": ["Apache 2.4.53"], "exploits_available": False},
        {"cve_id": "CVE-2023-25690", "severity": "critical", "cvss_score": 9.8, "description": "Apache HTTP Server mod_proxy HTTP Request Smuggling", "affected_versions": ["Apache 2.4.0-2.4.55"], "exploits_available": True},
    ],
    
    # Nginx
    "nginx": [
        {"cve_id": "CVE-2021-23017", "severity": "high", "cvss_score": 8.1, "description": "nginx DNS Resolver Off-by-One Heap Write", "affected_versions": ["nginx 0.6.18-1.20.0"], "exploits_available": True},
        {"cve_id": "CVE-2022-41741", "severity": "high", "cvss_score": 7.0, "description": "nginx ngx_http_mp4_module Vulnerability", "affected_versions": ["nginx 1.1.3-1.23.1"], "exploits_available": False},
        {"cve_id": "CVE-2023-44487", "severity": "high", "cvss_score": 7.5, "description": "HTTP/2 Rapid Reset Attack", "affected_versions": ["nginx < 1.25.2"], "exploits_available": True},
    ],
    
    # SSH
    "ssh": [
        {"cve_id": "CVE-2018-15473", "severity": "medium", "cvss_score": 5.3, "description": "OpenSSH User Enumeration Vulnerability", "affected_versions": ["OpenSSH <= 7.7"], "exploits_available": True},
        {"cve_id": "CVE-2021-41617", "severity": "high", "cvss_score": 7.0, "description": "OpenSSH Privilege Escalation via supplemental groups", "affected_versions": ["OpenSSH 6.2-8.7"], "exploits_available": True},
        {"cve_id": "CVE-2023-38408", "severity": "critical", "cvss_score": 9.8, "description": "OpenSSH ssh-agent Remote Code Execution", "affected_versions": ["OpenSSH < 9.3p2"], "exploits_available": True},
        {"cve_id": "CVE-2024-6387", "severity": "critical", "cvss_score": 8.1, "description": "OpenSSH regreSSHion - Remote Unauthenticated Code Execution", "affected_versions": ["OpenSSH < 9.8"], "exploits_available": True},
    ],
    
    # MySQL
    "mysql": [
        {"cve_id": "CVE-2023-21980", "severity": "high", "cvss_score": 7.5, "description": "MySQL Server Vulnerability in InnoDB", "affected_versions": ["MySQL 5.7.x", "MySQL 8.0.x"], "exploits_available": False},
        {"cve_id": "CVE-2023-22084", "severity": "high", "cvss_score": 7.5, "description": "MySQL Server Vulnerability in Server: InnoDB", "affected_versions": ["MySQL 8.0.34"], "exploits_available": False},
        {"cve_id": "CVE-2024-20960", "severity": "high", "cvss_score": 7.1, "description": "MySQL Server Vulnerability in Server: Optimizer", "affected_versions": ["MySQL 8.0.35-8.0.36"], "exploits_available": False},
        {"cve_id": "CVE-2012-2122", "severity": "critical", "cvss_score": 9.8, "description": "MySQL Authentication Bypass", "affected_versions": ["MySQL 5.1.x-5.5.23"], "exploits_available": True},
    ],
    
    # PostgreSQL
    "postgresql": [
        {"cve_id": "CVE-2023-2454", "severity": "high", "cvss_score": 7.5, "description": "PostgreSQL Schema Privilege Escalation", "affected_versions": ["PostgreSQL < 15.3"], "exploits_available": False},
        {"cve_id": "CVE-2023-2455", "severity": "high", "cvss_score": 7.2, "description": "PostgreSQL Row Security Policies Disregard user ID changes", "affected_versions": ["PostgreSQL < 15.3"], "exploits_available": False},
        {"cve_id": "CVE-2023-39417", "severity": "high", "cvss_score": 8.8, "description": "PostgreSQL Extension Script @substitutions@ within quoting allow SQL injection", "affected_versions": ["PostgreSQL < 15.4"], "exploits_available": True},
        {"cve_id": "CVE-2024-0985", "severity": "high", "cvss_score": 8.0, "description": "PostgreSQL Late privilege drop in REFRESH MATERIALIZED VIEW CONCURRENTLY", "affected_versions": ["PostgreSQL < 16.2"], "exploits_available": False},
    ],
    
    # Redis
    "redis": [
        {"cve_id": "CVE-2022-0543", "severity": "critical", "cvss_score": 10.0, "description": "Redis Lua Sandbox Escape and Remote Code Execution", "affected_versions": ["Redis < 6.2.7", "Redis < 6.0.17"], "exploits_available": True},
        {"cve_id": "CVE-2023-28856", "severity": "high", "cvss_score": 8.8, "description": "Redis Authenticated Users Command Execution via Specially Crafted Lua Scripts", "affected_versions": ["Redis < 7.0.11"], "exploits_available": True},
        {"cve_id": "CVE-2023-41053", "severity": "high", "cvss_score": 7.5, "description": "Redis Denial of Service via Specially Crafted SORT Command", "affected_versions": ["Redis < 7.2.1"], "exploits_available": False},
    ],
    
    # MongoDB
    "mongodb": [
        {"cve_id": "CVE-2021-20329", "severity": "high", "cvss_score": 7.5, "description": "MongoDB Server Denial of Service", "affected_versions": ["MongoDB < 4.4.6"], "exploits_available": False},
        {"cve_id": "CVE-2023-1409", "severity": "high", "cvss_score": 8.8, "description": "MongoDB Server Privilege Escalation", "affected_versions": ["MongoDB < 6.0.5"], "exploits_available": True},
    ],
    
    # FTP
    "ftp": [
        {"cve_id": "CVE-2015-3306", "severity": "high", "cvss_score": 7.5, "description": "ProFTPD mod_copy Remote Command Execution", "affected_versions": ["ProFTPD 1.3.5"], "exploits_available": True},
        {"cve_id": "CVE-2019-12815", "severity": "critical", "cvss_score": 9.8, "description": "ProFTPD mod_copy Arbitrary File Write", "affected_versions": ["ProFTPD 1.3.5-1.3.6"], "exploits_available": True},
        {"cve_id": "CVE-2020-9273", "severity": "critical", "cvss_score": 9.8, "description": "ProFTPD Memory Disclosure and Remote Code Execution", "affected_versions": ["ProFTPD < 1.3.7"], "exploits_available": True},
    ],
    
    # Telnet
    "telnet": [
        {"cve_id": "CVE-2020-10188", "severity": "critical", "cvss_score": 9.8, "description": "Telnet Daemon Utility Argument Injection", "affected_versions": ["telnetd < 0.17"], "exploits_available": True},
    ],
    
    # SMTP
    "smtp": [
        {"cve_id": "CVE-2020-28017", "severity": "high", "cvss_score": 7.8, "description": "Exim Heap-Based Buffer Overflow", "affected_versions": ["Exim < 4.94.2"], "exploits_available": True},
        {"cve_id": "CVE-2023-42115", "severity": "critical", "cvss_score": 9.8, "description": "Exim SMTP Challenge Response Heap Overflow", "affected_versions": ["Exim < 4.96.1"], "exploits_available": True},
    ],
    
    # DNS
    "domain": [
        {"cve_id": "CVE-2020-25681", "severity": "high", "cvss_score": 8.1, "description": "Dnsmasq Heap-Based Buffer Overflow", "affected_versions": ["Dnsmasq < 2.83"], "exploits_available": True},
        {"cve_id": "CVE-2023-28450", "severity": "high", "cvss_score": 7.5, "description": "Dnsmasq Denial of Service", "affected_versions": ["Dnsmasq < 2.90"], "exploits_available": False},
    ],
    
    # Java/Tomcat
    "java": [
        {"cve_id": "CVE-2021-44228", "severity": "critical", "cvss_score": 10.0, "description": "Apache Log4j2 Remote Code Execution (Log4Shell)", "affected_versions": ["Log4j 2.0-2.14.1"], "exploits_available": True},
        {"cve_id": "CVE-2022-42889", "severity": "critical", "cvss_score": 9.8, "description": "Apache Commons Text Remote Code Execution (Text4Shell)", "affected_versions": ["Commons Text 1.5-1.9"], "exploits_available": True},
        {"cve_id": "CVE-2023-20860", "severity": "high", "cvss_score": 7.5, "description": "Spring Framework DoS via Data Binding", "affected_versions": ["Spring Framework 5.3.0-5.3.25"], "exploits_available": False},
    ],
    
    # PHP
    "php": [
        {"cve_id": "CVE-2019-11043", "severity": "critical", "cvss_score": 9.8, "description": "PHP-FPM Underflow RCE", "affected_versions": ["PHP 7.1.x-7.3.x"], "exploits_available": True},
        {"cve_id": "CVE-2021-21702", "severity": "high", "cvss_score": 7.5, "description": "PHP NULL Pointer Dereference", "affected_versions": ["PHP 7.3.x-8.0.x"], "exploits_available": False},
        {"cve_id": "CVE-2024-4577", "severity": "critical", "cvss_score": 9.8, "description": "PHP CGI Argument Injection", "affected_versions": ["PHP 8.1.x-8.3.x"], "exploits_available": True},
    ],
    
    # Docker
    "docker": [
        {"cve_id": "CVE-2024-21626", "severity": "high", "cvss_score": 8.6, "description": "runc Container Breakout (Leaky Vessels)", "affected_versions": ["runc < 1.1.12"], "exploits_available": True},
        {"cve_id": "CVE-2019-5736", "severity": "critical", "cvss_score": 8.6, "description": "runc Container Escape", "affected_versions": ["runc < 1.0-rc6"], "exploits_available": True},
    ],
    
    # Kubernetes
    "kubernetes": [
        {"cve_id": "CVE-2023-3676", "severity": "high", "cvss_score": 8.8, "description": "Kubernetes Privilege Escalation", "affected_versions": ["Kubernetes < 1.28.1"], "exploits_available": True},
        {"cve_id": "CVE-2023-3955", "severity": "high", "cvss_score": 8.2, "description": "Kubernetes Insufficient Input Sanitization", "affected_versions": ["Kubernetes < 1.28.1"], "exploits_available": False},
    ],
    
    # Elasticsearch
    "elasticsearch": [
        {"cve_id": "CVE-2021-22145", "severity": "critical", "cvss_score": 9.8, "description": "Elasticsearch Uncontrolled Resource Consumption", "affected_versions": ["Elasticsearch < 7.13.3"], "exploits_available": True},
        {"cve_id": "CVE-2023-31418", "severity": "high", "cvss_score": 8.2, "description": "Elasticsearch Privilege Escalation", "affected_versions": ["Elasticsearch < 8.8.1"], "exploits_available": False},
    ],
    
    # Jenkins
    "jenkins": [
        {"cve_id": "CVE-2024-23897", "severity": "critical", "cvss_score": 9.8, "description": "Jenkins Arbitrary File Read", "affected_versions": ["Jenkins < 2.442"], "exploits_available": True},
        {"cve_id": "CVE-2023-27898", "severity": "high", "cvss_score": 8.8, "description": "Jenkins CSRF Protection Bypass", "affected_versions": ["Jenkins < 2.319.2"], "exploits_available": True},
    ],
    
    # GitLab
    "gitlab": [
        {"cve_id": "CVE-2023-7028", "severity": "critical", "cvss_score": 10.0, "description": "GitLab Account Takeover via Password Reset", "affected_versions": ["GitLab 16.1.0-16.1.5"], "exploits_available": True},
        {"cve_id": "CVE-2023-5356", "severity": "high", "cvss_score": 8.8, "description": "GitLab SAML Authentication Bypass", "affected_versions": ["GitLab < 16.5.1"], "exploits_available": True},
    ],
}


def query_local_cve(service_name: str, version: str = None) -> List[CVEInfo]:
    """
    从本地数据库查询CVE
    
    Args:
        service_name: 服务名称
        version: 版本号（可选）
        
    Returns:
        CVE信息列表
    """
    service_name_lower = service_name.lower()
    
    # 查找匹配的服务
    cves = []
    for service_key, service_cves in LOCAL_CVE_DATABASE.items():
        if service_key in service_name_lower or service_name_lower in service_key:
            for cve_data in service_cves:
                cve = CVEInfo(
                    cve_id=cve_data["cve_id"],
                    severity=cve_data["severity"],
                    cvss_score=cve_data["cvss_score"],
                    description=cve_data["description"],
                    affected_versions=cve_data.get("affected_versions", []),
                    exploits_available=cve_data.get("exploits_available", False),
                    exploit_links=[]
                )
                cves.append(cve)
    
    return cves


def add_cve_to_local_db(service: str, cve_data: Dict):
    """
    添加CVE到本地数据库
    
    Args:
        service: 服务名称
        cve_data: CVE数据字典
    """
    if service not in LOCAL_CVE_DATABASE:
        LOCAL_CVE_DATABASE[service] = []
    
    LOCAL_CVE_DATABASE[service].append(cve_data)
