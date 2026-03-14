#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试原始Telnet连接
"""

import socket
import time

def test_connection():
    print("Testing raw connection to 10.129.98.72:23")
    print("=" * 60)
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        
        print("[*] Connecting...")
        s.connect(("10.129.98.72", 23))
        print("[+] Connected!")
        
        # 接收初始数据
        print("[*] Receiving initial data...")
        data = s.recv(4096)
        
        print(f"[+] Received {len(data)} bytes")
        print(f"Raw hex: {data.hex()}")
        print(f"Decoded: {data.decode('utf-8', errors='ignore')}")
        
        s.close()
        
    except socket.timeout:
        print("[-] Connection timeout")
    except Exception as e:
        print(f"[-] Error: {e}")

if __name__ == "__main__":
    test_connection()
