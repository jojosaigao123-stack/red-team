# -*- coding: utf-8 -*-
"""
Port Scanner Module - 端口扫描模块
使用nmap进行端口扫描
"""

import asyncio
import logging
import xml.etree.ElementTree as ET
from typing import List, Optional
import subprocess
import tempfile
import os

from .models import OpenPort, ScanConfig, ScanMode
from .config import (
    NMAP_PATH, TOP_100_PORTS, TOP_1000_PORTS, TOP_10000_PORTS, ALL_PORTS,
    SCAN_MODE_PORTS
)
from .utils import is_valid_port, parse_port_range

logger = logging.getLogger(__name__)


class PortScanner:
    """端口扫描器"""
    
    def __init__(self):
        self._check_nmap_installed()
    
    def _check_nmap_installed(self):
        """检查nmap是否已安装"""
        try:
            result = subprocess.run(
                [NMAP_PATH, '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                logger.info(f"Nmap found: {result.stdout.split()[2]}")
            else:
                logger.warning("Nmap not found or not working properly")
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            logger.error(f"Nmap check failed: {e}")
    
    async def scan_ports(
        self,
        target: str,
        ports: str,
        scan_type: str = 'connect',
        timeout: int = 30
    ) -> List[OpenPort]:
        """
        扫描指定端口 - 默认使用Python扫描器（不需要管理员权限）
        
        Args:
            target: 目标IP
            ports: 端口范围（如 "1-1000" 或 "80,443,8080"）
            scan_type: 扫描类型 (connect=Python扫描, syn=nmap扫描)
            timeout: 超时时间（秒）
            
        Returns:
            开放端口列表
        """
        logger.info(f"Scanning ports {ports} on {target} using {scan_type} scan")
        
        # 默认使用Python扫描器（不需要管理员权限）
        if scan_type == 'connect' or scan_type == 'python':
            return await self._scan_with_python(target, ports, timeout)
        
        # 如果指定syn扫描，尝试使用nmap（需要管理员权限）
        try:
            return await self._scan_with_nmap(target, ports, scan_type, timeout)
        except Exception as e:
            error_msg = str(e)
            logger.warning(f"Nmap failed: {error_msg}, falling back to Python scanner")
            return await self._scan_with_python(target, ports, timeout)
    
    async def _scan_with_nmap(
        self,
        target: str,
        ports: str,
        scan_type: str,
        timeout: int
    ) -> List[OpenPort]:
        """使用nmap扫描 - 不过滤，直接返回nmap结果"""
        # 构建nmap命令
        cmd = [NMAP_PATH]
        
        # 扫描类型
        if scan_type == 'syn':
            cmd.append('-sS')
        elif scan_type == 'connect':
            cmd.append('-sT')
        elif scan_type == 'udp':
            cmd.append('-sU')
        else:
            cmd.append('-sS')
        
        # 端口范围
        cmd.extend(['-p', ports])
        
        # 基本选项
        cmd.extend([
            '-Pn',
            '--open',
            '-T4',
            '-oX', '-',
            target
        ])
        
        # 执行nmap扫描
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=timeout + 10
        )
        
        if process.returncode != 0:
            error_msg = stderr.decode()
            logger.error(f"Nmap scan failed: {error_msg}")
            
            # 如果是权限问题，回退到Python扫描
            if 'requires root' in error_msg.lower() or 'administrator' in error_msg.lower():
                logger.warning("Nmap requires admin privileges, falling back to Python scan")
                return await self._scan_with_python(target, ports, timeout)
            
            raise Exception(f"Nmap failed: {error_msg}")
        
        # 解析XML输出
        return self._parse_nmap_xml(stdout.decode())
    
    def _measure_network_latency(self, target: str) -> float:
        """
        🌐 测量到目标的网络延迟
        通过尝试连接几个常见端口来测量实际网络延迟
        返回建议的超时时间（秒）
        """
        import socket
        import time
        
        # 测试端口列表（常见端口，至少有一个可能开放或快速响应）
        test_ports = [80, 443, 22, 21, 445, 139, 3389, 8080]
        latencies = []
        
        logger.info(f"🌐 Measuring network latency to {target}...")
        
        for port in test_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(10.0)  # 测量时使用较长超时
                
                start_time = time.time()
                result = sock.connect_ex((target, port))
                elapsed = time.time() - start_time
                
                sock.close()
                
                # 无论成功还是失败（RST），都记录响应时间
                # 因为RST也能反映网络延迟
                if elapsed < 10.0:  # 没有超时
                    latencies.append(elapsed)
                    logger.debug(f"Port {port} responded in {elapsed:.3f}s (result={result})")
                    
                    # 如果找到一个快速响应的端口，可以提前结束
                    if elapsed < 0.5 and len(latencies) >= 2:
                        break
                        
            except Exception as e:
                logger.debug(f"Port {port} test failed: {e}")
                continue
        
        if not latencies:
            # 无法测量延迟，使用保守的默认值
            logger.warning("⚠️ Could not measure latency, using conservative timeout (5s)")
            return 5.0
        
        # 计算平均延迟，并加上安全裕量
        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)
        
        # 建议超时 = 最大延迟 * 3 + 0.5s裕量，但至少0.5秒，最多15秒
        suggested_timeout = min(max(max_latency * 3 + 0.5, 0.5), 15.0)
        
        logger.info(f"📊 Network latency: avg={avg_latency:.3f}s, max={max_latency:.3f}s")
        logger.info(f"⏱️ Suggested timeout: {suggested_timeout:.2f}s")
        
        return suggested_timeout

    async def _scan_with_python(
        self,
        target: str,
        ports: str,
        timeout: int
    ) -> List[OpenPort]:
        """
        🚀 优化版Python端口扫描器
        采用两阶段扫描策略：
        1. 快速TCP连接探测（自适应超时，高并发）
        2. 仅对开放端口进行Banner/服务探测
        """
        logger.info(f"🚀 Using optimized Python scanner for {target}")
        
        # 解析端口列表
        port_list = []
        for part in ports.split(','):
            if '-' in part:
                start, end = map(int, part.split('-'))
                port_list.extend(range(start, end + 1))
            else:
                port_list.append(int(part))
        
        # 限制端口数量
        if len(port_list) > 65535:
            logger.warning(f"Too many ports ({len(port_list)}), limiting to 65535")
            port_list = port_list[:65535]
        
        total_ports = len(port_list)
        logger.info(f"⚡ Scanning {total_ports} ports with optimized Python scanner")
        
        # ========== 网络质量检测 ==========
        # 先测量网络延迟，自动调整超时时间
        measured_timeout = self._measure_network_latency(target)
        
        # ========== 第一阶段：快速TCP连接探测 ==========
        logger.info("📡 Phase 1: Fast TCP connect scan...")
        
        import concurrent.futures
        import socket
        
        candidate_ports = []  # 可能开放的端口
        
        # 根据端口数量和网络质量动态调整参数
        # 核心策略：延迟越高，越需要高并发来掩盖延迟
        
        # 基础并发数设置
        if total_ports <= 100:
            max_workers = 100
        elif total_ports <= 1000:
            max_workers = 500
        else:
            max_workers = 1000  # 始终保持高并发，类似Nmap的min-parallelism
            
        # 超时时间设置：实测延迟 + 缓冲时间
        # Nmap策略：initial_rtt_timeout 默认为 1s (局域网) 或 4s (广域网)
        if measured_timeout < 0.5:
            # 极速网络
            connect_timeout = 0.8
        else:
            # 慢速网络：给予足够时间，但不浪费
            # 如果测得 4s，这里设置为 5.5s，足够覆盖波动
            connect_timeout = min(measured_timeout + 1.5, 8.0)
            
        logger.info(f"⚙️ Using {max_workers} workers, {connect_timeout:.2f}s timeout (High Concurrency Mode)")
        
        # 预估扫描时间
        # 在高并发下，扫描时间主要取决于批次数量和单批最长耗时
        batches = (total_ports + max_workers - 1) // max_workers
        
        # 估算公式：批次数 * (平均RTT + 少量缓冲)
        # 这是一个概率估算，假设每批中大部分端口会快速返回(RST)，少部分超时
        estimated_seconds = batches * connect_timeout
        
        if estimated_seconds > 60:
            logger.info(f"⏳ Estimated scan time: ~{estimated_seconds/60:.1f} minutes")
        else:
            logger.info(f"⏳ Estimated scan time: ~{estimated_seconds:.0f} seconds")
        
        # 分批扫描以显示进度
        batch_size = 2000
        scanned = 0
        
        for batch_start in range(0, total_ports, batch_size):
            batch_ports = port_list[batch_start:batch_start + batch_size]
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                # 提交批次任务
                future_to_port = {
                    executor.submit(self._fast_check_port, target, port, connect_timeout): port
                    for port in batch_ports
                }
                
                # 收集结果
                for future in concurrent.futures.as_completed(future_to_port):
                    port = future_to_port[future]
                    try:
                        is_open = future.result()
                        if is_open:
                            candidate_ports.append(port)
                    except Exception as e:
                        logger.debug(f"Port {port} check error: {e}")
            
            scanned += len(batch_ports)
            if total_ports > 1000:
                logger.info(f"📊 Progress: {scanned}/{total_ports} ({100*scanned//total_ports}%) - Found {len(candidate_ports)} candidates")
        
        logger.info(f"✅ Phase 1 complete: {len(candidate_ports)} candidate ports found")
        
        if not candidate_ports:
            logger.info("❌ No open ports found")
            return []
        
        # ========== 第二阶段：Banner/服务探测（仅对候选端口） ==========
        logger.info(f"🔍 Phase 2: Service detection on {len(candidate_ports)} ports...")
        
        open_ports = []
        
        # 对候选端口进行详细探测（使用较长超时）
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(100, len(candidate_ports))) as executor:
            future_to_port = {
                executor.submit(self._verify_port_with_banner, target, port): port
                for port in candidate_ports
            }
            
            for future in concurrent.futures.as_completed(future_to_port):
                port = future_to_port[future]
                try:
                    result = future.result()
                    if result:
                        port_num, service_name, banner = result
                        open_ports.append(OpenPort(
                            port=port_num,
                            protocol='tcp',
                            state='open',
                            service=service_name or self._guess_service(port_num),
                            banner=banner
                        ))
                        logger.info(f"✅ Port {port_num} OPEN - {service_name or 'unknown'}")
                except Exception as e:
                    logger.debug(f"Port {port} verify error: {e}")
        
        # 按端口号排序
        open_ports.sort(key=lambda x: x.port)
        
        logger.info(f"🎯 Scan complete: {len(open_ports)} open ports confirmed")
        return open_ports
    
    def _fast_check_port(self, target: str, port: int, timeout: float = 0.5) -> bool:
        """
        ⚡ 快速检查端口是否开放（仅TCP连接，不做任何数据交互）
        这是速度的关键：只检查TCP握手是否成功
        """
        import socket
        
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((target, port))
            return result == 0
        except:
            return False
        finally:
            if sock:
                try:
                    sock.close()
                except:
                    pass
    
    def _verify_port_with_banner(self, target: str, port: int) -> tuple:
        """
        🔍 验证端口并获取Banner/服务信息
        仅对已确认开放的端口调用
        返回: (port, service_name, banner) 或 None
        """
        import socket
        
        sock = None
        service_name = None
        banner = ""
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2.0)  # 连接超时2秒
            
            result = sock.connect_ex((target, port))
            if result != 0:
                return None
            
            # 尝试接收banner（FTP、SSH等服务会主动发送）
            sock.settimeout(1.5)
            try:
                data = sock.recv(1024)
                if data:
                    banner = data.decode('utf-8', errors='ignore').strip()
                    service_name = self._detect_service_from_banner(banner, port)
                    return (port, service_name, banner[:200])
            except socket.timeout:
                pass
            except:
                pass
            
            # 尝试发送HTTP请求
            try:
                sock.send(b'GET / HTTP/1.0\r\nHost: ' + target.encode() + b'\r\n\r\n')
                sock.settimeout(1.5)
                data = sock.recv(1024)
                if data:
                    banner = data.decode('utf-8', errors='ignore').strip()
                    if 'HTTP/' in banner:
                        service_name = 'http'
                    return (port, service_name, banner[:200])
            except:
                pass
            
            # 连接成功但无法获取banner，仍然算开放
            return (port, None, "")
            
        except:
            return None
        finally:
            if sock:
                try:
                    sock.close()
                except:
                    pass
    
    def _detect_service_from_banner(self, banner: str, port: int) -> str:
        """根据Banner检测服务类型"""
        banner_lower = banner.lower()
        
        # 常见服务特征
        if 'ssh' in banner_lower:
            return 'ssh'
        elif 'ftp' in banner_lower or '220 ' in banner:
            return 'ftp'
        elif 'smtp' in banner_lower or '220 ' in banner and 'mail' in banner_lower:
            return 'smtp'
        elif 'http/' in banner_lower:
            return 'http'
        elif 'mysql' in banner_lower:
            return 'mysql'
        elif 'postgresql' in banner_lower:
            return 'postgresql'
        elif 'redis' in banner_lower:
            return 'redis'
        elif 'mongodb' in banner_lower:
            return 'mongodb'
        elif 'telnet' in banner_lower:
            return 'telnet'
        elif 'pop3' in banner_lower or '+ok' in banner_lower:
            return 'pop3'
        elif 'imap' in banner_lower:
            return 'imap'
        
        return None
    
    def _check_port_sync(self, target: str, port: int) -> tuple:
        """
        检查单个端口是否开放（同步版本，兼容旧代码）
        现在使用快速检测 + 验证的组合
        """
        if self._fast_check_port(target, port, 0.5):
            result = self._verify_port_with_banner(target, port)
            if result:
                return (port, True)
        return (port, False)
    
    async def _check_port_python(self, target: str, port: int) -> tuple:
        """
        检查单个端口是否开放（Python实现）
        使用TCP Connect + Banner抓取验证
        优化超时时间，避免扫描过慢
        """
        try:
            # 步骤1: TCP连接测试（快速超时）
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port),
                timeout=2.0  # 连接超时2秒
            )
            
            # 步骤2: 尝试读取banner/响应（关键！）
            # 这是区分真实服务和假端口的关键
            try:
                # 等待服务器主动发送数据（如FTP banner）
                banner = await asyncio.wait_for(reader.read(512), timeout=1.0)  # Banner超时1秒
                
                # 收到数据 = 真实服务
                writer.close()
                await writer.wait_closed()
                return (port, True)
                
            except asyncio.TimeoutError:
                # 超时没收到数据，可能是HTTP等需要客户端先发送请求的服务
                # 尝试发送通用探测数据
                try:
                    # 发送HTTP GET请求（最常见的协议）
                    writer.write(b'GET / HTTP/1.0\r\n\r\n')
                    await writer.drain()
                    
                    # 等待响应
                    response = await asyncio.wait_for(reader.read(512), timeout=1.0)  # HTTP超时1秒
                    
                    writer.close()
                    await writer.wait_closed()
                    
                    # 收到响应 = 真实服务
                    if response and len(response) > 0:
                        return (port, True)
                    else:
                        # 连接成功但无响应 = 假端口
                        return (port, False)
                        
                except:
                    # 发送请求失败或无响应 = 假端口
                    writer.close()
                    await writer.wait_closed()
                    return (port, False)
            
        except ConnectionRefusedError:
            # 连接被拒绝 = 端口关闭
            return (port, False)
        except asyncio.TimeoutError:
            # 连接超时 = 端口关闭或被过滤
            return (port, False)
        except OSError:
            # 网络错误 = 端口不可达
            return (port, False)
        except Exception as e:
            logger.debug(f"Port {port} check error: {e}")
            return (port, False)
    
    def _guess_service(self, port: int) -> str:
        """根据端口号猜测服务名"""
        service_map = {
            21: 'ftp', 22: 'ssh', 23: 'telnet', 25: 'smtp', 53: 'dns',
            80: 'http', 110: 'pop3', 111: 'rpcbind', 135: 'msrpc', 139: 'netbios-ssn',
            143: 'imap', 443: 'https', 445: 'microsoft-ds', 993: 'imaps', 995: 'pop3s',
            1433: 'ms-sql-s', 1723: 'pptp', 3306: 'mysql', 3389: 'ms-wbt-server',
            5432: 'postgresql', 5900: 'vnc', 8000: 'http-alt', 8080: 'http-proxy',
            8443: 'https-alt', 8888: 'http-alt', 9000: 'http-alt'
        }
        return service_map.get(port, 'unknown')
    
    async def quick_scan(self, target: str) -> List[OpenPort]:
        """快速扫描（TOP 100端口）- 使用Python扫描器"""
        logger.info(f"Quick scan (TOP 100) on {target}")
        return await self.scan_ports(target, TOP_100_PORTS, 'connect', timeout=60)
    
    async def standard_scan(self, target: str) -> List[OpenPort]:
        """标准扫描（TOP 1000端口）- 使用Python扫描器"""
        logger.info(f"Standard scan (TOP 1000) on {target}")
        return await self.scan_ports(target, TOP_1000_PORTS, 'connect', timeout=300)
    
    async def full_scan(self, target: str) -> List[OpenPort]:
        """
        完整扫描（1-65535端口）
        
        Args:
            target: 目标IP
            
        Returns:
            开放端口列表
        """
        logger.info(f"Full scan (1-65535) on {target}")
        return await self.scan_ports(target, ALL_PORTS, 'syn', timeout=1800)
    
    async def stealth_scan(self, target: str, ports: str) -> List[OpenPort]:
        """
        隐蔽扫描
        
        Args:
            target: 目标IP
            ports: 端口范围
            
        Returns:
            开放端口列表
        """
        logger.info(f"Stealth scan on {target}")
        
        cmd = [
            NMAP_PATH,
            '-sS',  # SYN扫描
            '-p', ports,
            '-Pn',
            '--open',
            '-T2',  # 慢速扫描
            '--max-retries', '1',
            '--scan-delay', '1s',  # 扫描延迟
            '-f',  # 分片数据包
            '--data-length', '25',  # 随机数据长度
            '-oX', '-',
            target
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=600
            )
            
            if process.returncode != 0:
                logger.error(f"Stealth scan failed: {stderr.decode()}")
                return []
            
            return self._parse_nmap_xml(stdout.decode())
            
        except Exception as e:
            logger.error(f"Stealth scan error: {e}")
            return []
    
    async def scan_by_mode(self, target: str, mode: ScanMode) -> List[OpenPort]:
        """
        根据扫描模式扫描
        
        Args:
            target: 目标IP
            mode: 扫描模式
            
        Returns:
            开放端口列表
        """
        if mode == ScanMode.QUICK:
            return await self.quick_scan(target)
        elif mode == ScanMode.STANDARD:
            return await self.standard_scan(target)
        elif mode == ScanMode.FULL:
            return await self.full_scan(target)
        elif mode == ScanMode.STEALTH:
            ports = SCAN_MODE_PORTS.get('stealth', TOP_1000_PORTS)
            return await self.stealth_scan(target, ports)
        elif mode == ScanMode.HTB:
            # HTB模式：使用Python扫描器，扫描1-10000端口
            ports = SCAN_MODE_PORTS.get('htb', TOP_10000_PORTS)
            return await self.scan_ports(target, ports, 'connect', timeout=10)
        else:
            return await self.standard_scan(target)
    
    def _parse_nmap_xml(self, xml_output: str) -> List[OpenPort]:
        """
        解析nmap XML输出
        
        Args:
            xml_output: XML字符串
            
        Returns:
            开放端口列表
        """
        open_ports = []
        
        try:
            root = ET.fromstring(xml_output)
            
            # 查找所有主机
            for host in root.findall('.//host'):
                # 查找所有端口
                for port in host.findall('.//port'):
                    port_id = port.get('portid')
                    protocol = port.get('protocol', 'tcp')
                    
                    # 获取端口状态
                    state_elem = port.find('state')
                    if state_elem is not None:
                        state = state_elem.get('state', 'unknown')
                        reason = state_elem.get('reason', '')
                        
                        # 只添加开放的端口
                        if state == 'open':
                            # 获取服务名称（如果有）
                            service_elem = port.find('service')
                            service_name = None
                            if service_elem is not None:
                                service_name = service_elem.get('name')
                            
                            open_port = OpenPort(
                                port=int(port_id),
                                protocol=protocol,
                                state=state,
                                service=service_name,
                                reason=reason
                            )
                            open_ports.append(open_port)
                            logger.debug(f"Found open port: {port_id}/{protocol} ({service_name}) - reason: {reason}")
            
            logger.info(f"Parsed {len(open_ports)} open ports from nmap output")
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse nmap XML: {e}")
        except Exception as e:
            logger.error(f"Error parsing nmap output: {e}")
        
        return open_ports
    
    async def scan_udp_ports(self, target: str, ports: str = '53,67,68,69,123,161,162') -> List[OpenPort]:
        """
        扫描UDP端口
        
        Args:
            target: 目标IP
            ports: UDP端口列表
            
        Returns:
            开放的UDP端口列表
        """
        logger.info(f"Scanning UDP ports {ports} on {target}")
        
        cmd = [
            NMAP_PATH,
            '-sU',  # UDP扫描
            '-p', ports,
            '-Pn',
            '--open',
            '-T4',
            '--max-retries', '1',
            '-oX', '-',
            target
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=300
            )
            
            if process.returncode != 0:
                logger.warning(f"UDP scan completed with warnings: {stderr.decode()}")
            
            return self._parse_nmap_xml(stdout.decode())
            
        except Exception as e:
            logger.error(f"UDP scan error: {e}")
            return []


# 全局实例
_port_scanner = None


def get_port_scanner() -> PortScanner:
    """获取全局端口扫描器实例"""
    global _port_scanner
    if _port_scanner is None:
        _port_scanner = PortScanner()
    return _port_scanner
