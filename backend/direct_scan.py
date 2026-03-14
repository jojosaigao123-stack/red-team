#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
直接端口扫描 - 确保走OpenVPN
"""

import socket
import asyncio
from concurrent.futures import ThreadPoolExecutor

def scan_port(host, port):
    """扫描单个端口"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        result = sock.connect_ex((host, port))
        sock.close()
        return port if result == 0 else None
    except:
        return None

def main():
    host = "10.129.98.72"
    
    print("=" * 60)
    print("Direct Port Scan")
    print("=" * 60)
    print(f"Target: {host}")
    print()
    
    # 先扫描常见端口
    print("[*] Scanning common ports...")
    common_ports = [
        21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445,
        993, 995, 1723, 3306, 3389, 5432, 5900, 8000, 8080, 8443, 8888
    ]
    
    open_ports = []
    
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = [executor.submit(scan_port, host, port) for port in common_ports]
        for future in futures:
            result = future.result()
            if result:
                open_ports.append(result)
                print(f"[+] Port {result} OPEN")
    
    if not open_ports:
        print("\n[*] No common ports open, scanning all ports...")
        print("[*] This may take a while...")
        
        # 扫描所有端口
        all_ports = range(1, 65536)
        batch_size = 1000
        
        for i in range(0, 65536, batch_size):
            batch = list(all_ports)[i:i+batch_size]
            
            with ThreadPoolExecutor(max_workers=100) as executor:
                futures = [executor.submit(scan_port, host, port) for port in batch]
                for future in futures:
                    result = future.result()
                    if result:
                        open_ports.append(result)
                        print(f"[+] Port {result} OPEN")
            
            if i % 5000 == 0:
                print(f"[*] Scanned {i}/65535 ports...")
    
    print()
    print("=" * 60)
    print("Scan Results")
    print("=" * 60)
    
    if open_ports:
        print(f"\n[+] Found {len(open_ports)} open ports:\n")
        for port in sorted(open_ports):
            service = {
                21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
                80: "HTTP", 443: "HTTPS", 3306: "MySQL", 3389: "RDP"
            }.get(port, "Unknown")
            print(f"  {port:5d}  -  {service}")
    else:
        print("\n[-] No open ports found")
        print("\nPossible issues:")
        print("  1. Wrong network interface (Clash VPN instead of OpenVPN)")
        print("  2. Firewall blocking")
        print("  3. Machine is down")
    
    print()

if __name__ == "__main__":
    main()
