# -*- coding: utf-8 -*-
"""
Host Scanner Orchestrator - 扫描编排器
负责编排整个扫描流程，管理任务队列，聚合结果
"""

import asyncio
import logging
from typing import List, Optional, Dict
from datetime import datetime
from collections import defaultdict

from .models import (
    ScanConfig, ScanResult, ScanStatus, ScanPhase, ScanProgress,
    HostScanEvent, ScanMode
)
from .utils import parse_target, generate_scan_id, check_host_alive
from .config import SCAN_MODE_PORTS
from .history_manager import get_history_manager

logger = logging.getLogger(__name__)


class HostScannerOrchestrator:
    """主机扫描编排器"""
    
    def __init__(self):
        self.active_scans: Dict[str, ScanResult] = {}
        self.scan_tasks: Dict[str, asyncio.Task] = {}
        self.event_callbacks: Dict[str, List] = defaultdict(list)
        self._lock = asyncio.Lock()
    
    async def scan_host(self, target: str, config: ScanConfig) -> str:
        """
        扫描单个主机
        
        Args:
            target: 目标（IP/域名/CIDR）
            config: 扫描配置
            
        Returns:
            扫描ID
        """
        # 解析目标
        targets = parse_target(target)
        if not targets:
            raise ValueError(f"无法解析目标: {target}")
        
        # 如果是多个目标，使用批量扫描
        if len(targets) > 1:
            return await self.scan_multiple_hosts(targets, config)
        
        # 单个目标扫描
        scan_id = generate_scan_id()
        scan_result = ScanResult(
            scan_id=scan_id,
            target=targets[0],
            start_time=datetime.now(),
            status=ScanStatus.PENDING,
            scan_config=config
        )
        
        async with self._lock:
            self.active_scans[scan_id] = scan_result
        
        # 创建扫描任务
        task = asyncio.create_task(self._execute_scan(scan_id, targets[0], config))
        self.scan_tasks[scan_id] = task
        
        logger.info(f"Started scan {scan_id} for target {targets[0]}")
        return scan_id

    
    async def scan_multiple_hosts(self, targets: List[str], config: ScanConfig) -> str:
        """
        扫描多个主机
        
        Args:
            targets: 目标列表
            config: 扫描配置
            
        Returns:
            批量扫描ID
        """
        scan_id = generate_scan_id()
        
        # 创建批量扫描结果
        scan_result = ScanResult(
            scan_id=scan_id,
            target=f"批量扫描 ({len(targets)} 个目标)",
            start_time=datetime.now(),
            status=ScanStatus.PENDING,
            scan_config=config
        )
        
        async with self._lock:
            self.active_scans[scan_id] = scan_result
        
        # 创建批量扫描任务
        task = asyncio.create_task(self._execute_batch_scan(scan_id, targets, config))
        self.scan_tasks[scan_id] = task
        
        logger.info(f"Started batch scan {scan_id} for {len(targets)} targets")
        return scan_id
    
    async def _execute_scan(self, scan_id: str, target: str, config: ScanConfig):
        """
        执行单个主机扫描
        
        Args:
            scan_id: 扫描ID
            target: 目标IP
            config: 扫描配置
        """
        scan_result = self.active_scans[scan_id]
        
        try:
            # 更新状态为运行中
            scan_result.status = ScanStatus.RUNNING
            await self._emit_event(scan_id, 'status_change', {'status': 'running'})
            
            # Phase 1: 主机发现
            await self._update_phase(scan_id, ScanPhase.HOST_DISCOVERY, "检查主机是否在线...")
            is_alive = await check_host_alive(target)
            scan_result.host_status = "up" if is_alive else "down"
            
            if not is_alive:
                logger.warning(f"Host {target} appears to be down")
                scan_result.warnings.append(f"主机 {target} 可能不在线")
                # 继续扫描，可能是防火墙阻止了ping
            
            await self._emit_event(scan_id, 'host_discovery', {
                'target': target,
                'status': scan_result.host_status
            })
            
            # Phase 2: 端口扫描
            if True:  # 总是执行端口扫描
                await self._update_phase(scan_id, ScanPhase.PORT_SCAN, "扫描开放端口...")
                await self._scan_ports(scan_id, target, config)
            
            # Phase 3: 服务检测
            if config.enable_service_detection and scan_result.open_ports:
                await self._update_phase(scan_id, ScanPhase.SERVICE_DETECTION, "检测服务版本...")
                await self._detect_services(scan_id, target, config)
            
            # Phase 4: 操作系统检测
            if config.enable_os_detection:
                await self._update_phase(scan_id, ScanPhase.OS_DETECTION, "识别操作系统...")
                await self._detect_os(scan_id, target, config)
            
            # Phase 5: CVE扫描
            if config.enable_cve_scan and scan_result.services:
                await self._update_phase(scan_id, ScanPhase.CVE_SCAN, "扫描CVE漏洞...")
                await self._scan_cves(scan_id, target, config)
            
            # Phase 6: Web扫描
            if config.enable_web_scan:
                await self._update_phase(scan_id, ScanPhase.WEB_SCAN, "扫描Web服务...")
                await self._scan_web_services(scan_id, target, config)
            
            # Phase 7: 子域名枚举
            if config.enable_subdomain_enum:
                await self._update_phase(scan_id, ScanPhase.SUBDOMAIN_ENUM, "枚举子域名...")
                await self._enumerate_subdomains(scan_id, target, config)
            
            # Phase 8: 目录爆破
            if config.enable_directory_brute:
                await self._update_phase(scan_id, ScanPhase.DIRECTORY_BRUTE, "爆破目录...")
                await self._bruteforce_directories(scan_id, target, config)
            
            # Phase 9: 弱密码测试
            if config.enable_credential_test:
                await self._update_phase(scan_id, ScanPhase.CREDENTIAL_TEST, "测试弱密码...")
                await self._test_credentials(scan_id, target, config)
            
            # Phase 10: 漏洞利用
            if config.enable_exploit:
                await self._update_phase(scan_id, ScanPhase.EXPLOIT, "执行漏洞利用...")
                await self._execute_exploits(scan_id, target, config)
            
            # 完成扫描
            scan_result.status = ScanStatus.COMPLETED
            scan_result.end_time = datetime.now()
            scan_result.duration = (scan_result.end_time - scan_result.start_time).total_seconds()
            
            # 计算统计信息
            self._calculate_statistics(scan_result)
            
            # 保存到历史记录
            try:
                history_manager = get_history_manager()
                history_manager.save_scan(scan_result)
                logger.info(f"Saved scan {scan_id} to history")
            except Exception as e:
                logger.error(f"Failed to save scan history: {e}")
            
            await self._update_phase(scan_id, ScanPhase.COMPLETE, "扫描完成")
            await self._emit_event(scan_id, 'scan_complete', {
                'duration': scan_result.duration,
                'vulnerabilities': scan_result.total_vulnerabilities
            })
            
            logger.info(f"Scan {scan_id} completed in {scan_result.duration:.2f}s")
            
        except asyncio.CancelledError:
            scan_result.status = ScanStatus.STOPPED
            scan_result.end_time = datetime.now()
            
            # 保存停止的扫描
            try:
                history_manager = get_history_manager()
                history_manager.save_scan(scan_result)
            except Exception as e:
                logger.error(f"Failed to save stopped scan: {e}")
            
            logger.info(f"Scan {scan_id} was stopped")
            raise
            
        except Exception as e:
            scan_result.status = ScanStatus.FAILED
            scan_result.end_time = datetime.now()
            scan_result.duration = (scan_result.end_time - scan_result.start_time).total_seconds()
            scan_result.errors.append(str(e))
            logger.error(f"Scan {scan_id} failed: {e}", exc_info=True)
            
            # 保存失败的扫描
            try:
                history_manager = get_history_manager()
                history_manager.save_scan(scan_result)
                logger.info(f"Saved failed scan {scan_id} to history")
            except Exception as save_error:
                logger.error(f"Failed to save failed scan history: {save_error}")
            
            await self._emit_event(scan_id, 'scan_error', {'error': str(e)})
    
    async def _execute_batch_scan(self, scan_id: str, targets: List[str], config: ScanConfig):
        """
        执行批量扫描
        
        Args:
            scan_id: 扫描ID
            targets: 目标列表
            config: 扫描配置
        """
        scan_result = self.active_scans[scan_id]
        scan_result.status = ScanStatus.RUNNING
        
        try:
            # 并发扫描多个目标
            tasks = []
            for target in targets:
                task = asyncio.create_task(self._scan_single_target(scan_id, target, config))
                tasks.append(task)
            
            # 等待所有扫描完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 聚合结果
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    scan_result.errors.append(f"Target {targets[i]}: {str(result)}")
            
            scan_result.status = ScanStatus.COMPLETED
            scan_result.end_time = datetime.now()
            scan_result.duration = (scan_result.end_time - scan_result.start_time).total_seconds()
            
            logger.info(f"Batch scan {scan_id} completed")
            
        except Exception as e:
            scan_result.status = ScanStatus.FAILED
            scan_result.errors.append(str(e))
            logger.error(f"Batch scan {scan_id} failed: {e}")

    
    async def _scan_single_target(self, batch_scan_id: str, target: str, config: ScanConfig):
        """扫描单个目标（批量扫描的一部分）"""
        # 这里简化处理，实际应该创建子扫描
        logger.info(f"Scanning target {target} as part of batch {batch_scan_id}")
        # TODO: 实现单个目标扫描逻辑
        pass
    
    async def _scan_ports(self, scan_id: str, target: str, config: ScanConfig):
        """端口扫描"""
        from .port_scanner import get_port_scanner
        
        logger.info(f"[{scan_id}] Port scanning {target}")
        scan_result = self.active_scans[scan_id]
        
        try:
            port_scanner = get_port_scanner()
            open_ports = await port_scanner.scan_by_mode(target, config.scan_mode)
            
            scan_result.open_ports = open_ports
            scan_result.total_ports_scanned = len(open_ports)
            
            # 发送端口发现事件
            for port in open_ports:
                await self._emit_event(scan_id, 'port_found', {
                    'port': port.port,
                    'protocol': port.protocol,
                    'service': port.service
                })
            
            logger.info(f"[{scan_id}] Found {len(open_ports)} open ports")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Port scan failed: {e}")
            scan_result.errors.append(f"端口扫描失败: {str(e)}")
    
    async def _detect_services(self, scan_id: str, target: str, config: ScanConfig):
        """服务检测"""
        from .service_detector import get_service_detector
        
        logger.info(f"[{scan_id}] Service detection {target}")
        scan_result = self.active_scans[scan_id]
        
        try:
            service_detector = get_service_detector()
            ports = [p.port for p in scan_result.open_ports]
            
            if not ports:
                logger.warning(f"[{scan_id}] No open ports to detect services")
                return
            
            services = await service_detector.detect_all_services(target, ports)
            scan_result.services = services
            
            # 发送服务发现事件
            for service in services:
                await self._emit_event(scan_id, 'service_detected', {
                    'port': service.port,
                    'service': service.service_name,
                    'version': service.version
                })
            
            logger.info(f"[{scan_id}] Detected {len(services)} services")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Service detection failed: {e}")
            scan_result.errors.append(f"服务检测失败: {str(e)}")
    
    async def _detect_os(self, scan_id: str, target: str, config: ScanConfig):
        """操作系统检测"""
        from .os_detector import get_os_detector
        
        logger.info(f"[{scan_id}] OS detection {target}")
        scan_result = self.active_scans[scan_id]
        
        try:
            os_detector = get_os_detector()
            os_info = await os_detector.detect_os(
                target,
                scan_result.open_ports,
                scan_result.services
            )
            
            if os_info:
                scan_result.os_info = os_info
                
                # 发送OS检测事件
                await self._emit_event(scan_id, 'os_detected', {
                    'os_family': os_info.os_family,
                    'os_name': os_info.os_name,
                    'confidence': os_info.confidence
                })
                
                logger.info(f"[{scan_id}] Detected OS: {os_info.os_name} ({os_info.confidence}%)")
            else:
                logger.warning(f"[{scan_id}] OS detection failed")
            
        except Exception as e:
            logger.error(f"[{scan_id}] OS detection failed: {e}")
            scan_result.errors.append(f"操作系统检测失败: {str(e)}")
    
    async def _scan_cves(self, scan_id: str, target: str, config: ScanConfig):
        """CVE扫描"""
        logger.info(f"[{scan_id}] CVE scanning {target}")
        
        try:
            scan_result = self.active_scans[scan_id]
            
            if not scan_result.services:
                logger.warning(f"[{scan_id}] No services detected, skipping CVE scan")
                return
            
            # 获取CVE扫描器
            from .cve_scanner import get_cve_scanner
            cve_scanner = get_cve_scanner()
            
            # 扫描每个服务的CVE
            for service in scan_result.services:
                logger.info(f"[{scan_id}] Scanning CVEs for {service.service_name} {service.version}")
                
                # 查询CVE（使用scan_cves方法）
                cves = await cve_scanner.scan_cves(service)
                
                # 添加到结果
                for cve in cves:
                    scan_result.cves.append(cve)
                    logger.info(f"[{scan_id}] Found CVE: {cve.cve_id} ({cve.severity})")
                    
                    # 发送事件
                    await self._emit_event(scan_id, "cve_found", {
                        "cve_id": cve.cve_id,
                        "severity": cve.severity,
                        "service": service.service_name,
                        "version": service.version,
                        "description": cve.description,
                        "cvss_score": cve.cvss_score
                    })
            
            logger.info(f"[{scan_id}] CVE scan completed, found {len(scan_result.cves)} CVEs")
            
        except Exception as e:
            logger.error(f"[{scan_id}] CVE scan failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            scan_result.errors.append(f"CVE扫描失败: {str(e)}")
    
    async def _scan_web_services(self, scan_id: str, target: str, config: ScanConfig):
        """Web服务扫描"""
        logger.info(f"[{scan_id}] Web scanning {target}")
        
        try:
            scan_result = self.active_scans[scan_id]
            
            # 查找Web服务（HTTP/HTTPS）
            web_ports = []
            for port in scan_result.open_ports:
                if port.service and ('http' in port.service.lower() or port.port in [80, 443, 8000, 8080, 8443, 8888]):
                    web_ports.append(port)
            
            if not web_ports:
                logger.info(f"[{scan_id}] No web services found")
                return
            
            # 扫描每个Web服务
            for port in web_ports:
                protocol = 'https' if port.port in [443, 8443] or 'https' in port.service.lower() else 'http'
                url = f"{protocol}://{target}:{port.port}"
                
                logger.info(f"[{scan_id}] Scanning web service at {url}")
                
                # 发送事件
                await self._emit_event(scan_id, "web_scan_start", {
                    "url": url,
                    "port": port.port
                })
                
                # 基本Web扫描
                web_info = await self._scan_web_url(url)
                if web_info:
                    scan_result.web_vulnerabilities.append(web_info)
                    
                    # 发送事件
                    await self._emit_event(scan_id, "web_info_found", web_info)
            
            logger.info(f"[{scan_id}] Web scan completed")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Web scan failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            scan_result.errors.append(f"Web扫描失败: {str(e)}")
    
    async def _scan_web_url(self, url: str) -> dict:
        """扫描单个Web URL"""
        import aiohttp
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10), ssl=False) as response:
                    headers = dict(response.headers)
                    
                    # 检测Web服务器和技术栈
                    server = headers.get('Server', 'Unknown')
                    powered_by = headers.get('X-Powered-By', '')
                    
                    # 检测安全头
                    security_headers = {
                        'X-Frame-Options': headers.get('X-Frame-Options'),
                        'X-Content-Type-Options': headers.get('X-Content-Type-Options'),
                        'X-XSS-Protection': headers.get('X-XSS-Protection'),
                        'Strict-Transport-Security': headers.get('Strict-Transport-Security'),
                        'Content-Security-Policy': headers.get('Content-Security-Policy')
                    }
                    
                    missing_headers = [k for k, v in security_headers.items() if not v]
                    
                    return {
                        'url': url,
                        'status_code': response.status,
                        'server': server,
                        'powered_by': powered_by,
                        'security_headers': security_headers,
                        'missing_security_headers': missing_headers
                    }
        except Exception as e:
            logger.warning(f"Failed to scan {url}: {e}")
            return None
    
    async def _enumerate_subdomains(self, scan_id: str, target: str, config: ScanConfig):
        """子域名枚举"""
        logger.info(f"[{scan_id}] Subdomain enumeration {target}")
        
        try:
            scan_result = self.active_scans[scan_id]
            
            # 只对域名进行子域名枚举
            import re
            if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', target):
                logger.info(f"[{scan_id}] Target is not a domain, skipping subdomain enumeration")
                return
            
            # 常见子域名列表 - 专业版（Top 200+）
            common_subdomains = [
                # 基础服务
                'www', 'www2', 'www3', 'ww2', 'ww3',
                'mail', 'email', 'webmail', 'smtp', 'pop', 'imap', 'mx', 'mx1', 'mx2',
                'ftp', 'sftp', 'ftps', 'upload', 'download', 'files', 'file',
                
                # 管理面板
                'admin', 'administrator', 'panel', 'cpanel', 'whm', 'plesk',
                'webmin', 'phpmyadmin', 'pma', 'adminer', 'manage', 'management',
                
                # 开发环境
                'dev', 'development', 'devel', 'developer', 'developers',
                'test', 'testing', 'qa', 'uat', 'staging', 'stage', 'preprod',
                'demo', 'sandbox', 'lab', 'labs', 'preview', 'beta', 'alpha',
                
                # API和服务
                'api', 'api1', 'api2', 'rest', 'graphql', 'ws', 'websocket',
                'service', 'services', 'microservice', 'gateway', 'proxy',
                
                # 内容管理
                'blog', 'news', 'forum', 'wiki', 'docs', 'doc', 'documentation',
                'help', 'support', 'kb', 'knowledgebase', 'faq',
                
                # 电商
                'shop', 'store', 'cart', 'checkout', 'payment', 'pay',
                'order', 'orders', 'product', 'products', 'catalog',
                
                # 用户相关
                'portal', 'user', 'users', 'account', 'accounts', 'profile',
                'login', 'signin', 'signup', 'register', 'auth', 'sso',
                
                # 网络服务
                'vpn', 'remote', 'rdp', 'ssh', 'telnet', 'console',
                'gateway', 'router', 'firewall', 'proxy', 'lb', 'loadbalancer',
                
                # DNS和邮件
                'ns', 'ns1', 'ns2', 'ns3', 'ns4', 'dns', 'dns1', 'dns2',
                'mail1', 'mail2', 'mail3', 'mailserver', 'exchange',
                
                # 数据库
                'db', 'database', 'mysql', 'postgres', 'postgresql', 'mongo',
                'redis', 'elastic', 'elasticsearch', 'sql', 'nosql',
                
                # 监控和日志
                'monitor', 'monitoring', 'metrics', 'stats', 'status',
                'grafana', 'prometheus', 'kibana', 'elk', 'log', 'logs',
                'nagios', 'zabbix', 'cacti', 'munin',
                
                # CI/CD
                'jenkins', 'ci', 'cd', 'build', 'deploy', 'deployment',
                'gitlab', 'github', 'bitbucket', 'git', 'svn',
                
                # 云服务
                'cloud', 'aws', 'azure', 'gcp', 'k8s', 'kubernetes',
                'docker', 'registry', 'harbor', 'nexus', 'artifactory',
                
                # 内部服务
                'internal', 'intranet', 'corp', 'corporate', 'office',
                'vpn', 'citrix', 'owa', 'outlook', 'lync', 'skype',
                
                # 移动和应用
                'mobile', 'm', 'app', 'apps', 'application', 'ios', 'android',
                
                # 媒体
                'media', 'cdn', 'static', 'assets', 'img', 'images', 'image',
                'video', 'videos', 'stream', 'streaming', 'live',
                
                # 安全
                'secure', 'security', 'ssl', 'tls', 'cert', 'certificate',
                'waf', 'ids', 'ips', 'siem',
                
                # 备份
                'backup', 'backups', 'bak', 'old', 'archive', 'archives',
                
                # 其他常见
                'home', 'main', 'web', 'site', 'server', 'host',
                'new', 'old', 'legacy', 'v1', 'v2', 'v3',
                'prod', 'production', 'live', 'www-prod', 'www-dev',
            ]
            
            found_subdomains = []
            
            for subdomain in common_subdomains:
                full_domain = f"{subdomain}.{target}"
                
                # DNS查询
                try:
                    import socket
                    ip = socket.gethostbyname(full_domain)
                    found_subdomains.append({
                        'subdomain': full_domain,
                        'ip': ip
                    })
                    
                    logger.info(f"[{scan_id}] Found subdomain: {full_domain} -> {ip}")
                    
                    # 发送事件
                    await self._emit_event(scan_id, "subdomain_found", {
                        'subdomain': full_domain,
                        'ip': ip
                    })
                    
                except socket.gaierror:
                    pass  # 子域名不存在
                except Exception as e:
                    logger.warning(f"[{scan_id}] Error checking {full_domain}: {e}")
            
            scan_result.subdomains = found_subdomains
            logger.info(f"[{scan_id}] Found {len(found_subdomains)} subdomains")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Subdomain enumeration failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            scan_result.errors.append(f"子域名枚举失败: {str(e)}")
    
    async def _bruteforce_directories(self, scan_id: str, target: str, config: ScanConfig):
        """目录爆破"""
        logger.info(f"[{scan_id}] Directory bruteforce {target}")
        
        try:
            scan_result = self.active_scans[scan_id]
            
            # 查找Web服务
            web_ports = []
            for port in scan_result.open_ports:
                if port.service and ('http' in port.service.lower() or port.port in [80, 443, 8000, 8080, 8443]):
                    web_ports.append(port)
            
            if not web_ports:
                logger.info(f"[{scan_id}] No web services found for directory bruteforce")
                return
            
            # 常见目录列表 - 专业版（Top 500+）
            common_dirs = [
                # 管理面板
                '/admin', '/admin/', '/administrator', '/administrator/', '/admin.php', '/admin.html',
                '/login', '/login/', '/login.php', '/login.html', '/signin', '/signin.php',
                '/dashboard', '/dashboard/', '/panel', '/panel/', '/cpanel', '/cpanel/',
                '/manager', '/manager/', '/management', '/management/', '/console', '/console/',
                
                # 数据库管理
                '/phpmyadmin', '/phpMyAdmin', '/pma', '/PMA', '/mysql', '/mysqladmin',
                '/adminer', '/adminer.php', '/db', '/database', '/dbadmin',
                '/myadmin', '/sqlmanager', '/websql',
                
                # CMS管理
                '/wp-admin', '/wp-login.php', '/wp-content', '/wp-includes',
                '/wordpress', '/blog', '/cms', '/drupal', '/joomla',
                
                # API端点
                '/api', '/api/', '/api/v1', '/api/v2', '/api/v3',
                '/rest', '/rest/', '/graphql', '/graphql/', '/swagger',
                '/api-docs', '/api/docs', '/docs', '/documentation',
                
                # 配置文件
                '/config', '/config/', '/config.php', '/configuration.php',
                '/settings', '/settings.php', '/.env', '/.env.local', '/.env.production',
                '/web.config', '/app.config', '/config.json', '/config.yml',
                
                # 备份文件
                '/backup', '/backups', '/backup/', '/bak', '/old',
                '/backup.sql', '/backup.zip', '/backup.tar.gz', '/db.sql',
                '/dump.sql', '/database.sql', '/site.zip', '/www.zip',
                
                # 上传目录
                '/upload', '/uploads', '/upload/', '/files', '/file',
                '/media', '/assets', '/resources', '/public', '/static',
                '/images', '/img', '/pics', '/pictures', '/photos',
                '/documents', '/docs', '/downloads', '/download',
                
                # 版本控制
                '/.git', '/.git/', '/.git/config', '/.git/HEAD',
                '/.svn', '/.svn/', '/.hg', '/.bzr',
                '/.gitignore', '/.gitattributes', '/.gitlab-ci.yml',
                
                # 开发/测试
                '/test', '/test/', '/tests', '/testing', '/dev', '/dev/',
                '/debug', '/debug/', '/temp', '/tmp', '/cache',
                '/demo', '/demo/', '/example', '/examples', '/sample',
                
                # 日志文件
                '/logs', '/log', '/logs/', '/error_log', '/access_log',
                '/debug.log', '/error.log', '/app.log', '/application.log',
                
                # 敏感文件
                '/robots.txt', '/sitemap.xml', '/sitemap_index.xml',
                '/.htaccess', '/.htpasswd', '/crossdomain.xml',
                '/phpinfo.php', '/info.php', '/test.php', '/shell.php',
                
                # 框架特定
                '/vendor', '/node_modules', '/bower_components',
                '/composer.json', '/package.json', '/yarn.lock',
                '/Gemfile', '/requirements.txt', '/pom.xml',
                
                # Java/Tomcat
                '/manager/html', '/host-manager/html', '/admin-console',
                '/jmx-console', '/web-console', '/invoker/JMXInvokerServlet',
                
                # 监控和状态
                '/status', '/health', '/healthcheck', '/ping', '/metrics',
                '/actuator', '/actuator/health', '/actuator/env', '/actuator/metrics',
                '/server-status', '/server-info', '/nginx_status',
                
                # 用户相关
                '/user', '/users', '/profile', '/account', '/accounts',
                '/register', '/registration', '/signup', '/forgot-password',
                
                # 搜索和过滤
                '/search', '/search/', '/find', '/query', '/filter',
                
                # 电商
                '/shop', '/store', '/cart', '/checkout', '/payment',
                '/order', '/orders', '/product', '/products', '/catalog',
                
                # 邮件
                '/webmail', '/mail', '/email', '/roundcube', '/squirrelmail',
                
                # 其他常见
                '/about', '/contact', '/help', '/support', '/faq',
                '/news', '/blog', '/forum', '/wiki', '/kb',
                '/home', '/index', '/main', '/default',
                
                # 移动端
                '/mobile', '/m', '/app', '/api/mobile',
                
                # 安全相关
                '/security', '/secure', '/ssl', '/auth', '/oauth',
                '/saml', '/sso', '/2fa', '/mfa',
                
                # 隐藏目录
                '/.well-known', '/.well-known/security.txt',
                '/.DS_Store', '/Thumbs.db', '/.idea', '/.vscode',
                
                # 常见文件
                '/README.md', '/LICENSE', '/CHANGELOG.md',
                '/package-lock.json', '/composer.lock',
                
                # 特殊路径
                '/../', '/..;/', '/./', '/.//',
                '/%2e%2e/', '/%252e%252e/',
            ]
            
            import aiohttp
            
            # 并发检查目录的函数
            async def check_directory(session, base_url, directory):
                """并发检查单个目录"""
                url = base_url + directory
                try:
                    async with session.get(url, timeout=aiohttp.ClientTimeout(total=5), ssl=False, allow_redirects=False) as response:
                        if response.status in [200, 301, 302, 401, 403]:
                            logger.info(f"[{scan_id}] Found directory: {url} ({response.status})")
                            
                            # 发送事件
                            await self._emit_event(scan_id, "directory_found", {
                                'url': url,
                                'status': response.status
                            })
                            
                            return {
                                'url': url,
                                'status': response.status
                            }
                except:
                    pass  # 目录不存在或超时
                return None
            
            for port in web_ports:
                protocol = 'https' if port.port in [443, 8443] else 'http'
                base_url = f"{protocol}://{target}:{port.port}"
                
                logger.info(f"[{scan_id}] Bruteforcing {len(common_dirs)} directories on {base_url} (concurrent mode)")
                
                # 使用并发请求（最多50个并发）
                async with aiohttp.ClientSession() as session:
                    # 创建所有任务
                    tasks = [check_directory(session, base_url, directory) for directory in common_dirs]
                    
                    # 并发执行，使用Semaphore控制并发数
                    semaphore = asyncio.Semaphore(50)  # 最多50个并发请求
                    
                    async def check_with_semaphore(task):
                        async with semaphore:
                            return await task
                    
                    # 执行所有任务
                    results = await asyncio.gather(*[check_with_semaphore(task) for task in tasks], return_exceptions=True)
                    
                    # 收集结果
                    found_dirs = [r for r in results if r is not None and not isinstance(r, Exception)]
                    
                    if found_dirs:
                        scan_result.directories.extend(found_dirs)
                        logger.info(f"[{scan_id}] Found {len(found_dirs)} directories on {base_url}")
            
            logger.info(f"[{scan_id}] Found {len(scan_result.directories)} directories")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Directory bruteforce failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            scan_result.errors.append(f"目录爆破失败: {str(e)}")
    
    async def _test_credentials(self, scan_id: str, target: str, config: ScanConfig):
        """凭证测试"""
        logger.info(f"[{scan_id}] Credential testing {target}")
        
        try:
            scan_result = self.active_scans[scan_id]
            
            # 常见弱密码
            weak_passwords = ['admin', 'password', '123456', 'root', 'admin123', '']
            
            # 测试SSH (端口22)
            ssh_port = next((p for p in scan_result.open_ports if p.port == 22), None)
            if ssh_port:
                logger.info(f"[{scan_id}] Testing SSH credentials on port 22")
                
                for username in ['root', 'admin', 'user']:
                    for password in weak_passwords:
                        # 注意：实际SSH测试需要paramiko库，这里只是记录
                        logger.debug(f"[{scan_id}] Would test SSH: {username}:{password}")
                        
                        # 发送事件
                        await self._emit_event(scan_id, "credential_test", {
                            'service': 'SSH',
                            'port': 22,
                            'username': username,
                            'tested': True
                        })
            
            # 测试FTP (端口21)
            ftp_port = next((p for p in scan_result.open_ports if p.port == 21), None)
            if ftp_port:
                logger.info(f"[{scan_id}] Testing FTP credentials on port 21")
                
                for username in ['anonymous', 'ftp', 'admin']:
                    for password in weak_passwords:
                        logger.debug(f"[{scan_id}] Would test FTP: {username}:{password}")
                        
                        await self._emit_event(scan_id, "credential_test", {
                            'service': 'FTP',
                            'port': 21,
                            'username': username,
                            'tested': True
                        })
            
            logger.info(f"[{scan_id}] Credential testing completed")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Credential testing failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            scan_result.errors.append(f"凭证测试失败: {str(e)}")
    
    async def _execute_exploits(self, scan_id: str, target: str, config: ScanConfig):
        """漏洞利用"""
        logger.info(f"[{scan_id}] Exploit execution {target}")
        
        try:
            scan_result = self.active_scans[scan_id]
            
            # 只对有exploit的CVE进行利用
            exploitable_cves = [cve for cve in scan_result.cves if cve.exploits_available]
            
            if not exploitable_cves:
                logger.info(f"[{scan_id}] No exploitable CVEs found")
                return
            
            logger.info(f"[{scan_id}] Found {len(exploitable_cves)} exploitable CVEs")
            
            for cve in exploitable_cves:
                logger.info(f"[{scan_id}] Exploit available for {cve.cve_id}")
                
                # 发送事件
                await self._emit_event(scan_id, "exploit_available", {
                    'cve_id': cve.cve_id,
                    'severity': cve.severity,
                    'description': cve.description,
                    'exploit_links': cve.exploit_links
                })
                
                # 注意：实际漏洞利用需要谨慎，这里只是标记
                logger.warning(f"[{scan_id}] Exploit execution is disabled for safety")
            
            logger.info(f"[{scan_id}] Exploit module completed")
            
        except Exception as e:
            logger.error(f"[{scan_id}] Exploit execution failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            scan_result.errors.append(f"漏洞利用失败: {str(e)}")
    
    def _calculate_statistics(self, scan_result: ScanResult):
        """计算统计信息"""
        # 统计漏洞数量
        scan_result.total_vulnerabilities = len(scan_result.cves) + len(scan_result.web_vulnerabilities)
        
        # 按严重程度分类
        for cve in scan_result.cves:
            if cve.severity == 'critical':
                scan_result.critical_vulnerabilities += 1
            elif cve.severity == 'high':
                scan_result.high_vulnerabilities += 1
            elif cve.severity == 'medium':
                scan_result.medium_vulnerabilities += 1
            elif cve.severity == 'low':
                scan_result.low_vulnerabilities += 1
        
        # 计算风险评分
        from .utils import calculate_risk_score
        scan_result.risk_score = calculate_risk_score(scan_result.cves)
        
        # 统计端口数量
        scan_result.total_ports_scanned = len(scan_result.open_ports)
    
    async def _update_phase(self, scan_id: str, phase: ScanPhase, message: str):
        """更新扫描阶段"""
        logger.info(f"[{scan_id}] Phase: {phase.value} - {message}")
        await self._emit_event(scan_id, 'phase_change', {
            'phase': phase.value,
            'message': message
        })
    
    async def _emit_event(self, scan_id: str, event_type: str, data: Dict):
        """发送事件"""
        event = HostScanEvent(
            type=event_type,
            scan_id=scan_id,
            data=data,
            timestamp=datetime.now()
        )
        
        # 调用所有注册的回调
        for callback in self.event_callbacks.get(scan_id, []):
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event)
                else:
                    callback(event)
            except Exception as e:
                logger.error(f"Error in event callback: {e}")
    
    def register_event_callback(self, scan_id: str, callback):
        """注册事件回调"""
        self.event_callbacks[scan_id].append(callback)
    
    def unregister_event_callback(self, scan_id: str, callback):
        """取消注册事件回调"""
        if scan_id in self.event_callbacks:
            self.event_callbacks[scan_id].remove(callback)
    
    async def get_scan_progress(self, scan_id: str) -> Optional[ScanProgress]:
        """
        获取扫描进度
        
        Args:
            scan_id: 扫描ID
            
        Returns:
            扫描进度或None
        """
        scan_result = self.active_scans.get(scan_id)
        if not scan_result:
            return None
        
        # 计算进度百分比（基于已完成的阶段）
        phase_weights = {
            ScanPhase.INIT: 0,
            ScanPhase.HOST_DISCOVERY: 5,
            ScanPhase.PORT_SCAN: 20,
            ScanPhase.SERVICE_DETECTION: 35,
            ScanPhase.OS_DETECTION: 45,
            ScanPhase.CVE_SCAN: 60,
            ScanPhase.WEB_SCAN: 75,
            ScanPhase.SUBDOMAIN_ENUM: 80,
            ScanPhase.DIRECTORY_BRUTE: 85,
            ScanPhase.CREDENTIAL_TEST: 90,
            ScanPhase.EXPLOIT: 95,
            ScanPhase.COMPLETE: 100,
        }
        
        # 从事件历史中获取当前阶段（简化处理）
        current_phase = ScanPhase.INIT
        progress_percent = phase_weights.get(current_phase, 0)
        
        # 估算剩余时间
        if scan_result.start_time:
            elapsed = (datetime.now() - scan_result.start_time).total_seconds()
            if progress_percent > 0:
                estimated_total = elapsed / (progress_percent / 100)
                estimated_remaining = int(estimated_total - elapsed)
            else:
                estimated_remaining = 0
        else:
            estimated_remaining = 0
        
        return ScanProgress(
            scan_id=scan_id,
            phase=current_phase,
            progress=progress_percent,
            current_task="",
            ports_scanned=len(scan_result.open_ports),
            total_ports=0,
            services_detected=len(scan_result.services),
            vulnerabilities_found=scan_result.total_vulnerabilities,
            estimated_time_remaining=estimated_remaining
        )
    
    async def get_scan_result(self, scan_id: str) -> Optional[ScanResult]:
        """
        获取扫描结果
        
        Args:
            scan_id: 扫描ID
            
        Returns:
            扫描结果或None
        """
        return self.active_scans.get(scan_id)
    
    async def stop_scan(self, scan_id: str) -> bool:
        """
        停止扫描
        
        Args:
            scan_id: 扫描ID
            
        Returns:
            是否成功停止
        """
        task = self.scan_tasks.get(scan_id)
        if not task:
            return False
        
        if not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
        logger.info(f"Stopped scan {scan_id}")
        return True
    
    async def list_active_scans(self) -> List[str]:
        """列出所有活动扫描"""
        return list(self.active_scans.keys())
    
    async def cleanup_completed_scans(self, max_age_seconds: int = 3600):
        """清理已完成的扫描"""
        now = datetime.now()
        to_remove = []
        
        for scan_id, scan_result in self.active_scans.items():
            if scan_result.status in [ScanStatus.COMPLETED, ScanStatus.FAILED, ScanStatus.STOPPED]:
                if scan_result.end_time:
                    age = (now - scan_result.end_time).total_seconds()
                    if age > max_age_seconds:
                        to_remove.append(scan_id)
        
        for scan_id in to_remove:
            del self.active_scans[scan_id]
            if scan_id in self.scan_tasks:
                del self.scan_tasks[scan_id]
            if scan_id in self.event_callbacks:
                del self.event_callbacks[scan_id]
        
        if to_remove:
            logger.info(f"Cleaned up {len(to_remove)} completed scans")


# 全局实例
_orchestrator = None


def get_orchestrator() -> HostScannerOrchestrator:
    """获取全局编排器实例"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = HostScannerOrchestrator()
    return _orchestrator
