#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动扫描HTB靶机 - 无需交互
"""

import asyncio
import socket
from typing import List, Tuple

async def scan_port(target: str, port: int, timeout: float = 0.5) -> Tuple[int, bool]:
    """扫描单个端口"""
    try:
        conn = asyncio.open_connection(target, port)
        reader, writer = await asyncio.wait_for(conn, timeout=timeout)
        writer.close()
        await writer.wait_closed()
        return port, True
    except:
        return port, False

async def scan_ports_batch(target: str, ports: List[int], batch_size: int = 200) -> List[int]:
    """批量扫描端口"""
    open_ports = []
    total = len(ports)
    
    print(f"\n[*] 开始扫描 {total} 个端口...")
    print(f"[*] 目标: {target}")
    print()
    
    for i in range(0, len(ports), batch_size):
        batch = ports[i:i+batch_size]
        tasks = [scan_port(target, port, timeout=0.5) for port in batch]
        results = await asyncio.gather(*tasks)
        
        for port, is_open in results:
            if is_open:
                open_ports.append(port)
                # 识别服务
                service = get_service_name(port)
                print(f"  ✅ 端口 {port:5d} 开放  -  {service}")
        
        scanned = min(i + batch_size, total)
        percent = scanned * 100 // total
        print(f"  进度: {scanned}/{total} ({percent}%)", end='\r')
    
    print()
    return open_ports

def get_service_name(port: int) -> str:
    """获取端口对应的服务名"""
    service_map = {
        21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
        80: "HTTP", 110: "POP3", 111: "RPC", 135: "MSRPC", 139: "NetBIOS",
        143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S",
        1433: "MSSQL", 1723: "PPTP", 3306: "MySQL", 3389: "RDP",
        5432: "PostgreSQL", 5900: "VNC", 8080: "HTTP-Proxy", 8443: "HTTPS-Alt",
        1337: "HTB-Common", 31337: "HTB-Elite", 9999: "HTB-Service"
    }
    return service_map.get(port, "Unknown")

async def main():
    target = "10.129.98.72"
    
    print("=" * 80)
    print(f"🔍 HTB自动端口扫描")
    print("=" * 80)
    
    # 常见的1000个端口
    common_ports = [
        # 标准服务
        21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
        1723, 3306, 3389, 5900, 8080, 8443, 8888,
        # HTB常见端口
        1337, 31337, 9999, 10000, 4444, 5555, 6666, 7777,
        # Top 1000
        *range(1, 1001)
    ]
    ports = sorted(set(common_ports))
    
    # 开始扫描
    open_ports = await scan_ports_batch(target, ports, batch_size=200)
    
    # 显示结果
    print()
    print("=" * 80)
    print("扫描结果")
    print("=" * 80)
    
    if open_ports:
        print(f"\n✅ 发现 {len(open_ports)} 个开放端口:\n")
        
        for port in sorted(open_ports):
            service = get_service_name(port)
            print(f"  {port:5d}  -  {service}")
        
        print()
        print("=" * 80)
        print("攻击建议")
        print("=" * 80)
        print()
        
        # 根据开放端口给出建议
        if 445 in open_ports:
            print("🔥 发现SMB (445) - 可以尝试:")
            print("   python backend/htb_exploit_tool.py")
            print("   选择: CVE-2020-0796 (SMBGhost) 或 CVE-2017-0143 (EternalBlue)")
            print()
        
        if 135 in open_ports:
            print("🔥 发现RPC (135) - 可以尝试:")
            print("   python backend/htb_exploit_tool.py")
            print("   选择: CVE-2022-26809 (RPC Runtime)")
            print()
        
        if any(p in open_ports for p in [80, 443, 8080, 8443]):
            web_ports = [p for p in [80, 443, 8080, 8443] if p in open_ports]
            print(f"🌐 发现Web服务 {web_ports} - 可以尝试:")
            print("   python backend/scanner.py")
            print("   或访问浏览器查看")
            print()
        
        if 22 in open_ports:
            print("🔑 发现SSH (22) - 可以尝试:")
            print("   ssh user@10.129.98.72")
            print("   或暴力破解")
            print()
        
        if 3389 in open_ports:
            print("🖥️  发现RDP (3389) - 可以尝试:")
            print("   mstsc /v:10.129.98.72")
            print("   或BlueKeep exploit")
            print()
    
    else:
        print("\n❌ 没有发现开放端口")
        print("\n可能的原因:")
        print("  1. 防火墙阻止")
        print("  2. VPN连接问题")
        print("  3. 目标IP错误")
        print("\n建议:")
        print("  1. 检查VPN连接: ping 10.129.98.72")
        print("  2. 尝试完整扫描: nmap -p- 10.129.98.72")
        print("  3. 检查HTB靶机是否已启动")
    
    print()
    print("=" * 80)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[*] 用户中断")
    except Exception as e:
        print(f"\n[-] 错误: {e}")
        import traceback
        traceback.print_exc()
