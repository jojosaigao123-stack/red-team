#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试HTB靶机端口23
"""

import socket
import sys

def test_port(host, port=23, timeout=5):
    """测试端口是否开放"""
    print(f"[*] 测试 {host}:{port}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        result = sock.connect_ex((host, port))
        
        if result == 0:
            print(f"[+] 端口 {port} 开放!")
            
            # 尝试接收banner
            try:
                sock.settimeout(2)
                banner = sock.recv(1024)
                print(f"[+] Banner: {banner[:100]}")
            except:
                print("[*] 无法接收banner")
            
            sock.close()
            return True
        else:
            print(f"[-] 端口 {port} 关闭 (错误码: {result})")
            sock.close()
            return False
            
    except socket.timeout:
        print(f"[-] 连接超时")
        return False
    except socket.error as e:
        print(f"[-] Socket错误: {e}")
        return False
    except Exception as e:
        print(f"[-] 错误: {e}")
        return False


def scan_common_ports(host):
    """扫描常见端口"""
    common_ports = [21, 22, 23, 25, 80, 443, 3306, 3389, 8080, 8443]
    
    print(f"\n[*] 扫描常见端口: {host}")
    print("="*60)
    
    open_ports = []
    for port in common_ports:
        if test_port(host, port, timeout=3):
            open_ports.append(port)
        print()
    
    print("="*60)
    print(f"[+] 发现 {len(open_ports)} 个开放端口: {open_ports}")
    
    return open_ports


if __name__ == "__main__":
    # 默认HTB Meow IP（你需要更新为当前IP）
    host = "10.129.98.105"  # 从你的截图看到的IP
    
    if len(sys.argv) > 1:
        host = sys.argv[1]
    
    print("="*60)
    print("HTB端口23测试工具")
    print("="*60)
    print(f"目标: {host}")
    print()
    
    # 先测试端口23
    if test_port(host, 23):
        print("\n[+] 端口23确认开放!")
    else:
        print("\n[-] 端口23未开放，尝试扫描其他端口...")
        scan_common_ports(host)
