#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
端口扫描器性能测试
用于对比优化前后的扫描速度
"""

import asyncio
import time
import sys
import os

# 修复Windows控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from host_scanner.port_scanner import PortScanner


async def test_scan_speed():
    """测试扫描速度"""
    
    # 测试目标 - 使用本地回环地址测试
    test_targets = [
        ("127.0.0.1", "本地测试"),
    ]
    
    scanner = PortScanner()
    
    print("=" * 60)
    print("[*] Port Scanner Performance Test")
    print("=" * 60)
    
    for target, desc in test_targets:
        print(f"\n[*] Target: {target} ({desc})")
        print("-" * 40)
        
        # 测试1: TOP 100端口
        print("\n[+] Test 1: TOP 100 ports scan")
        start_time = time.time()
        result = await scanner.quick_scan(target)
        elapsed = time.time() - start_time
        print(f"    Done! Time: {elapsed:.2f}s, Found {len(result)} open ports")
        for port in result:
            print(f"      - Port {port.port}: {port.service or 'unknown'}")
        
        # 测试2: TOP 1000端口
        print("\n[+] Test 2: TOP 1000 ports scan")
        start_time = time.time()
        result = await scanner.standard_scan(target)
        elapsed = time.time() - start_time
        print(f"    Done! Time: {elapsed:.2f}s, Found {len(result)} open ports")
        
        # 测试3: 1-10000端口 (HTB模式)
        print("\n[+] Test 3: 1-10000 ports scan (HTB mode)")
        start_time = time.time()
        result = await scanner.scan_ports(target, "1-10000", 'connect', timeout=300)
        elapsed = time.time() - start_time
        print(f"    Done! Time: {elapsed:.2f}s, Found {len(result)} open ports")
        for port in result:
            banner_preview = port.banner[:50] + "..." if len(port.banner) > 50 else port.banner
            print(f"      - Port {port.port}: {port.service or 'unknown'} {banner_preview}")
    
    print("\n" + "=" * 60)
    print("[*] Test Complete!")
    print("=" * 60)


async def test_htb_target(ip: str):
    """测试HTB靶机"""
    scanner = PortScanner()
    
    print(f"\n[*] Scanning HTB target: {ip}")
    print("=" * 60)
    
    start_time = time.time()
    
    # HTB模式: 1-10000端口
    result = await scanner.scan_ports(ip, "1-10000", 'connect', timeout=300)
    
    elapsed = time.time() - start_time
    
    print("\n[*] Scan Results:")
    print(f"    Time: {elapsed:.2f}s")
    print(f"    Open ports: {len(result)}")
    print("-" * 40)
    
    for port in result:
        banner_preview = port.banner[:80] if port.banner else ""
        print(f"   {port.port}/tcp  {port.service or 'unknown':15s}  {banner_preview}")
    
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # 如果提供了IP参数，直接扫描该目标
        target_ip = sys.argv[1]
        asyncio.run(test_htb_target(target_ip))
    else:
        # 运行标准测试
        asyncio.run(test_scan_speed())
