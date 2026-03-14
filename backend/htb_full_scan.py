#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTB完整扫描
"""

import subprocess
import socket
import asyncio
from concurrent.futures import ThreadPoolExecutor

def scan_port(target, port):
    """扫描单个端口"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((target, port))
        sock.close()
        return port if result == 0 else None
    except:
        return None

async def scan_ports_async(target, ports):
    """异步扫描端口"""
    open_ports = []
    
    with ThreadPoolExecutor(max_workers=100) as executor:
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(executor, scan_port, target, port)
            for port in ports
        ]
        
        for i, task in enumerate(asyncio.as_completed(tasks)):
            result = await task
            if result:
                open_ports.append(result)
            
            if (i + 1) % 1000 == 0:
                print(f"  已扫描: {i+1}/{len(ports)} 端口...")
    
    return sorted(open_ports)

async def main():
    target = "10.129.98.72"
    
    print("=" * 80)
    print(f"HTB完整端口扫描: {target}")
    print("=" * 80)
    print()
    
    # 快速扫描常见端口
    print("[1] 快速扫描常见端口 (Top 1000)...")
    common_ports = list(range(1, 1001))
    open_ports = await scan_ports_async(target, common_ports)
    
    if open_ports:
        print(f"\n✅ 发现开放端口:")
        for port in open_ports:
            print(f"  - {port}/tcp")
    else:
        print("\n❌ 常见端口未发现开放端口")
    
    print()
    
    # 如果没找到，扫描所有端口
    if not open_ports:
        print("[2] 扫描所有端口 (1-65535)...")
        print("  (这可能需要几分钟...)")
        all_ports = list(range(1, 65536))
        open_ports = await scan_ports_async(target, all_ports)
        
        if open_ports:
            print(f"\n✅ 发现开放端口:")
            for port in open_ports:
                print(f"  - {port}/tcp")
        else:
            print("\n❌ 未发现任何开放端口")
    
    print()
    
    # 服务识别
    if open_ports:
        print("[3] 识别服务...")
        for port in open_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3)
                sock.connect((target, port))
                
                # 尝试获取banner
                try:
                    sock.send(b"GET / HTTP/1.0\r\n\r\n")
                    banner = sock.recv(1024).decode('utf-8', errors='ignore')
                    if banner:
                        print(f"  端口 {port}: {banner[:100]}")
                except:
                    print(f"  端口 {port}: 无法获取banner")
                
                sock.close()
            except:
                pass
    
    print()
    print("=" * 80)
    print("扫描完成")
    print("=" * 80)
    
    if open_ports:
        print(f"\n✅ 总共发现 {len(open_ports)} 个开放端口")
        print(f"\n下一步:")
        print(f"  1. 使用nmap详细扫描: nmap -sV -sC -p{','.join(map(str, open_ports))} {target}")
        print(f"  2. 访问Web服务: http://{target}:{open_ports[0]}")
        print(f"  3. 使用exploit工具攻击")
    else:
        print(f"\n❌ 未发现开放端口")
        print(f"\n可能的原因:")
        print(f"  1. 靶机已关闭")
        print(f"  2. 防火墙阻止")
        print(f"  3. VPN连接问题")

if __name__ == "__main__":
    asyncio.run(main())
