#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速完整扫描
"""

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

def scan_port(host, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.3)
        result = sock.connect_ex((host, port))
        sock.close()
        return (port, result == 0)
    except:
        return (port, False)

host = "10.129.98.72"
print(f"Scanning {host}...")
print()

open_ports = []

with ThreadPoolExecutor(max_workers=200) as executor:
    futures = {executor.submit(scan_port, host, port): port for port in range(1, 65536)}
    
    completed = 0
    for future in as_completed(futures):
        port, is_open = future.result()
        completed += 1
        
        if is_open:
            open_ports.append(port)
            print(f"[+] Port {port} OPEN")
        
        if completed % 5000 == 0:
            print(f"[*] Progress: {completed}/65535")

print()
print("=" * 60)
print(f"Found {len(open_ports)} open ports:")
for port in sorted(open_ports):
    print(f"  {port}")
