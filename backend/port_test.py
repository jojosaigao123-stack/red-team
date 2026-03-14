# -*- coding: utf-8 -*-
"""
端口连接测试 - 测试Redis和MongoDB端口是否真的可以建立TCP连接
"""

import socket
import time

target = "51cg1.com"
ip = "198.18.0.18"

print("="*80)
print("TCP Port Connection Test")
print("="*80)

ports = {
    6379: "Redis",
    27017: "MongoDB",
    3306: "MySQL",
    5432: "PostgreSQL"
}

for port, service in ports.items():
    print(f"\n[{service}] Port {port}")
    print("-"*40)
    
    # 测试1: 使用域名
    try:
        print(f"Testing with domain: {target}:{port}")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        start = time.time()
        result = sock.connect_ex((target, port))
        elapsed = time.time() - start
        sock.close()
        
        if result == 0:
            print(f"✅ CONNECTED (domain) - {elapsed:.2f}s")
        else:
            print(f"❌ FAILED (domain) - Error code: {result}")
    except Exception as e:
        print(f"❌ ERROR (domain): {e}")
    
    # 测试2: 使用IP
    try:
        print(f"Testing with IP: {ip}:{port}")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        start = time.time()
        result = sock.connect_ex((ip, port))
        elapsed = time.time() - start
        sock.close()
        
        if result == 0:
            print(f"✅ CONNECTED (IP) - {elapsed:.2f}s")
            
            # 尝试读取banner
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3)
                sock.connect((ip, port))
                sock.send(b"\n")
                banner = sock.recv(1024)
                if banner:
                    print(f"📝 Banner: {banner[:100]}")
                sock.close()
            except:
                print(f"📝 No banner received")
        else:
            print(f"❌ FAILED (IP) - Error code: {result}")
    except Exception as e:
        print(f"❌ ERROR (IP): {e}")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)

# 详细测试Redis
print("\n[REDIS DETAILED TEST]")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    sock.connect((ip, 6379))
    print("✅ TCP connection established")
    
    # 发送PING命令
    sock.send(b"PING\r\n")
    response = sock.recv(1024)
    print(f"Response to PING: {response}")
    
    # 发送INFO命令
    sock.send(b"INFO\r\n")
    response = sock.recv(4096)
    print(f"Response to INFO: {response[:200]}")
    
    sock.close()
except Exception as e:
    print(f"❌ Redis test failed: {e}")

# 详细测试MongoDB
print("\n[MONGODB DETAILED TEST]")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    sock.connect((ip, 27017))
    print("✅ TCP connection established")
    
    # MongoDB使用二进制协议，不能直接发送文本
    print("MongoDB uses binary protocol, need pymongo library")
    
    sock.close()
except Exception as e:
    print(f"❌ MongoDB test failed: {e}")

print("\n" + "="*80)
