#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试线程池版本的端口21检测
"""

import socket
import time


def test_port21_direct():
    """直接测试端口21"""
    print("\n" + "="*70)
    print("直接测试端口21（不通过扫描器）")
    print("="*70)
    
    target = "10.129.100.218"
    port = 21
    
    print(f"\n目标: {target}:{port}")
    
    try:
        # 步骤1: TCP连接
        print(f"\n[步骤1] TCP连接测试...")
        start = time.time()
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3.0)
        
        result = sock.connect_ex((target, port))
        elapsed = time.time() - start
        
        if result != 0:
            print(f"  ❌ 连接失败 (错误码: {result}, 耗时: {elapsed:.3f}秒)")
            sock.close()
            return
        
        print(f"  ✅ 连接成功 (耗时: {elapsed:.3f}秒)")
        
        # 步骤2: 读取Banner
        print(f"\n[步骤2] 读取FTP Banner...")
        start = time.time()
        
        sock.settimeout(2.0)
        try:
            banner = sock.recv(512)
            elapsed = time.time() - start
            
            if banner:
                print(f"  ✅ 收到Banner (长度: {len(banner)} 字节, 耗时: {elapsed:.3f}秒)")
                print(f"  内容: {banner[:100]}")
                sock.close()
                print(f"\n[结论] 端口21开放 ✅")
                return
            else:
                print(f"  ⚠️  收到空数据")
        except socket.timeout:
            elapsed = time.time() - start
            print(f"  ❌ 超时 (耗时: {elapsed:.3f}秒)")
        
        sock.close()
        print(f"\n[结论] 端口21状态未知")
        
    except Exception as e:
        print(f"  ❌ 异常: {e}")
        print(f"\n[结论] 端口21检测失败")


def test_port21_scanner():
    """通过扫描器测试端口21"""
    import sys
    import os
    import asyncio
    
    sys.path.insert(0, os.path.dirname(__file__))
    
    from host_scanner.port_scanner import get_port_scanner
    
    print("\n" + "="*70)
    print("通过扫描器测试端口21")
    print("="*70)
    
    async def scan():
        target = "10.129.100.218"
        scanner = get_port_scanner()
        
        print(f"\n目标: {target}")
        print(f"扫描端口: 21")
        
        results = await scanner.scan_ports(target, "21", 'connect', timeout=10)
        
        if results:
            print(f"\n✅ 端口21开放")
            for port_obj in results:
                print(f"  • {port_obj.port} - {port_obj.service}")
        else:
            print(f"\n❌ 端口21未检测到")
    
    asyncio.run(scan())


if __name__ == "__main__":
    # 测试1: 直接socket测试
    test_port21_direct()
    
    # 测试2: 通过扫描器测试
    test_port21_scanner()
    
    print(f"\n{'='*70}\n")
