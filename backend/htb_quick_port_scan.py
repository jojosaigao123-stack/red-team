#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTB快速端口扫描 - 异步高速扫描
"""

import asyncio
import socket
from typing import List, Tuple

async def scan_port(target: str, port: int, timeout: float = 1.0) -> Tuple[int, bool]:
    """扫描单个端口"""
    try:
        # 创建连接
        conn = asyncio.open_connection(target, port)
        reader, writer = await asyncio.wait_for(conn, timeout=timeout)
        writer.close()
        await writer.wait_closed()
        return port, True
    except:
        return port, False

async def scan_ports_batch(target: str, ports: List[int], batch_size: int = 100) -> List[int]:
    """批量扫描端口"""
    open_ports = []
    
    # 分批扫描
    for i in range(0, len(ports), batch_size):
        batch = ports[i:i+batch_size]
        tasks = [scan_port(target, port, timeout=0.5) for port in batch]
        results = await asyncio.gather(*tasks)
        
        # 收集开放的端口
        for port, is_open in results:
            if is_open:
                open_ports.append(port)
                print(f"  ✅ 端口 {port} 开放")
        
        # 显示进度
        scanned = min(i + batch_size, len(ports))
        print(f"  进度: {scanned}/{len(ports)} ({scanned*100//len(ports)}%)", end='\r')
    
    print()  # 换行
    return open_ports

async def main():
    target = input("目标IP [10.129.98.72]: ").strip() or "10.129.98.72"
    
    print("=" * 80)
    print(f"🔍 HTB快速端口扫描: {target}")
    print("=" * 80)
    print()
    
    # 选择扫描模式
    print("扫描模式:")
    print("  [1] 快速扫描 - 常见1000端口 (推荐)")
    print("  [2] 完整扫描 - 所有65535端口 (慢)")
    print("  [3] 自定义端口范围")
    
    choice = input("\n选择 [1]: ").strip() or "1"
    
    if choice == "1":
        # 常见的1000个端口
        common_ports = [
            21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
            1723, 3306, 3389, 5900, 8080, 8443, 8888,
            # Nmap top 1000
            *range(1, 1001)
        ]
        ports = sorted(set(common_ports))
        print(f"\n扫描 {len(ports)} 个常见端口...")
    
    elif choice == "2":
        ports = list(range(1, 65536))
        print(f"\n扫描所有 65535 个端口...")
        print("⚠️  这可能需要几分钟...")
    
    elif choice == "3":
        start = int(input("起始端口: ").strip() or "1")
        end = int(input("结束端口: ").strip() or "10000")
        ports = list(range(start, end + 1))
        print(f"\n扫描端口 {start}-{end}...")
    
    else:
        print("无效选择")
        return
    
    # 开始扫描
    print()
    open_ports = await scan_ports_batch(target, ports, batch_size=200)
    
    # 显示结果
    print()
    print("=" * 80)
    print("扫描结果")
    print("=" * 80)
    
    if open_ports:
        print(f"\n✅ 发现 {len(open_ports)} 个开放端口:\n")
        
        # 按端口分类
        service_map = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
            80: "HTTP", 110: "POP3", 111: "RPC", 135: "MSRPC", 139: "NetBIOS",
            143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S",
            1433: "MSSQL", 1723: "PPTP", 3306: "MySQL", 3389: "RDP",
            5432: "PostgreSQL", 5900: "VNC", 8080: "HTTP-Proxy", 8443: "HTTPS-Alt"
        }
        
        for port in sorted(open_ports):
            service = service_map.get(port, "Unknown")
            print(f"  {port:5d}  -  {service}")
        
        print()
        print("=" * 80)
        print("下一步建议")
        print("=" * 80)
        print()
        
        # 根据开放端口给出建议
        if 445 in open_ports:
            print("🔥 发现SMB (445) - 可以尝试:")
            print("   - CVE-2020-0796 (SMBGhost)")
            print("   - CVE-2017-0143 (EternalBlue)")
            print("   python backend/htb_exploit_tool.py")
            print()
        
        if 135 in open_ports:
            print("🔥 发现RPC (135) - 可以尝试:")
            print("   - CVE-2022-26809 (RPC Runtime)")
            print("   python backend/htb_exploit_tool.py")
            print()
        
        if 80 in open_ports or 443 in open_ports or 8080 in open_ports:
            print("🌐 发现Web服务 - 可以尝试:")
            print("   - Web漏洞扫描")
            print("   - SQL注入")
            print("   - 文件上传")
            print("   python backend/scanner.py")
            print()
        
        if 22 in open_ports:
            print("🔑 发现SSH (22) - 可以尝试:")
            print("   - 暴力破解")
            print("   - 已知漏洞利用")
            print()
        
        if 3389 in open_ports:
            print("🖥️  发现RDP (3389) - 可以尝试:")
            print("   - BlueKeep (CVE-2019-0708)")
            print("   - 暴力破解")
            print()
    
    else:
        print("\n❌ 没有发现开放端口")
        print("\n可能的原因:")
        print("  1. 防火墙阻止")
        print("  2. 主机真的离线")
        print("  3. 端口范围不对")
        print("\n建议:")
        print("  - 尝试完整扫描 (选项2)")
        print("  - 检查VPN连接")
        print("  - 确认目标IP正确")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[*] 用户中断")
    except Exception as e:
        print(f"\n[-] 错误: {e}")
        import traceback
        traceback.print_exc()
