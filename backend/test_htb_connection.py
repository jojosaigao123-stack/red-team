#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试HTB连接
"""

import subprocess
import socket

def test_htb_connection():
    """测试HTB连接"""
    target = "10.129.98.72"
    
    print("=" * 80)
    print("HTB连接诊断")
    print("=" * 80)
    print()
    
    # 1. 测试ping
    print("[1] 测试ping...")
    try:
        result = subprocess.run(
            ['ping', '-n', '4', target],
            capture_output=True,
            text=True,
            timeout=10
        )
        print(result.stdout)
        
        if "TTL=" in result.stdout or "ttl=" in result.stdout:
            print("✅ Ping成功 - 主机在线")
        else:
            print("❌ Ping失败 - 主机可能离线或阻止ICMP")
    except Exception as e:
        print(f"❌ Ping失败: {e}")
    
    print()
    
    # 2. 测试TCP连接 (常见端口)
    print("[2] 测试TCP端口...")
    common_ports = [21, 22, 80, 443, 445, 3389, 8080]
    
    for port in common_ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((target, port))
            sock.close()
            
            if result == 0:
                print(f"  ✅ 端口 {port} 开放")
            else:
                print(f"  ❌ 端口 {port} 关闭")
        except Exception as e:
            print(f"  ❌ 端口 {port} 测试失败: {e}")
    
    print()
    
    # 3. 检查本机VPN IP
    print("[3] 检查本机VPN IP...")
    try:
        result = subprocess.run(
            ['ipconfig'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        lines = result.stdout.split('\n')
        for i, line in enumerate(lines):
            if '10.10.' in line or 'tun' in line.lower():
                print(f"  {line.strip()}")
                if i + 1 < len(lines):
                    print(f"  {lines[i+1].strip()}")
        
        if '10.10.' in result.stdout:
            print("✅ HTB VPN已连接")
        else:
            print("❌ 未找到HTB VPN IP (10.10.x.x)")
    except Exception as e:
        print(f"❌ 检查失败: {e}")
    
    print()
    
    # 4. 测试路由
    print("[4] 测试路由...")
    try:
        result = subprocess.run(
            ['tracert', '-h', '5', '-w', '1000', target],
            capture_output=True,
            text=True,
            timeout=15
        )
        print(result.stdout[:500])
    except Exception as e:
        print(f"❌ Tracert失败: {e}")
    
    print()
    print("=" * 80)
    print("诊断完成")
    print("=" * 80)


if __name__ == "__main__":
    test_htb_connection()
