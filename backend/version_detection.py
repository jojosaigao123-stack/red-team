# -*- coding: utf-8 -*-
"""
版本检测 - 检测MySQL、Redis、MongoDB等服务的版本
"""

import socket
import re

target = "198.18.0.18"

print("="*80)
print("🔍 VERSION DETECTION - 51cg1.com")
print("="*80)
print()

# ============================================================================
# MySQL 版本检测
# ============================================================================
print("[1] MySQL Version Detection (Port 3306)")
print("-"*80)

try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    sock.connect((target, 3306))
    
    # MySQL会在连接时发送握手包，包含版本信息
    data = sock.recv(1024)
    
    if data:
        # MySQL握手包格式：
        # 1 byte: protocol version
        # n bytes: server version (null-terminated string)
        try:
            # 跳过protocol version (1 byte)
            version_start = 1
            version_end = data.find(b'\x00', version_start)
            
            if version_end > version_start:
                version = data[version_start:version_end].decode('utf-8', errors='ignore')
                print(f"✅ MySQL Version: {version}")
                
                # 提取主版本号
                version_match = re.search(r'(\d+\.\d+\.\d+)', version)
                if version_match:
                    main_version = version_match.group(1)
                    print(f"   Main Version: {main_version}")
                    
                    # 保存版本信息
                    with open("mysql_version.txt", "w") as f:
                        f.write(f"MySQL Version: {version}\n")
                        f.write(f"Main Version: {main_version}\n")
            else:
                print(f"❌ Cannot parse version from handshake")
                print(f"   Raw data: {data[:100]}")
        except Exception as e:
            print(f"❌ Error parsing version: {e}")
            print(f"   Raw data: {data[:100]}")
    else:
        print(f"❌ No handshake received")
    
    sock.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")

# ============================================================================
# Redis 版本检测
# ============================================================================
print("\n[2] Redis Version Detection (Port 6379)")
print("-"*80)

def send_redis_command(sock, *args):
    """发送Redis命令（RESP协议）"""
    command = f"*{len(args)}\r\n"
    for arg in args:
        arg_str = str(arg)
        command += f"${len(arg_str)}\r\n{arg_str}\r\n"
    sock.send(command.encode())
    time.sleep(0.5)
    return sock.recv(4096).decode('utf-8', errors='ignore')

try:
    import time
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)
    sock.connect((target, 6379))
    
    # 尝试获取INFO
    try:
        response = send_redis_command(sock, "INFO", "server")
        
        if response and not response.startswith("-"):
            print(f"✅ Redis INFO received")
            
            # 解析版本信息
            version_match = re.search(r'redis_version:(\S+)', response)
            if version_match:
                version = version_match.group(1)
                print(f"   Redis Version: {version}")
                
                # 保存版本信息
                with open("redis_version.txt", "w") as f:
                    f.write(f"Redis Version: {version}\n")
                    f.write(f"\nFull INFO:\n{response}\n")
            
            # 提取其他有用信息
            os_match = re.search(r'os:(\S+)', response)
            if os_match:
                print(f"   OS: {os_match.group(1)}")
            
            arch_match = re.search(r'arch_bits:(\d+)', response)
            if arch_match:
                print(f"   Architecture: {arch_match.group(1)}-bit")
        else:
            print(f"❌ Redis requires authentication or error")
            print(f"   Response: {response[:200]}")
    except socket.timeout:
        print(f"❌ Command timeout - Redis可能需要认证")
    
    sock.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")

# ============================================================================
# MongoDB 版本检测
# ============================================================================
print("\n[3] MongoDB Version Detection (Port 27017)")
print("-"*80)

try:
    from pymongo import MongoClient
    
    client = MongoClient(
        target,
        27017,
        serverSelectionTimeoutMS=10000
    )
    
    # 获取服务器信息
    server_info = client.server_info()
    version = server_info.get('version', 'Unknown')
    
    print(f"✅ MongoDB Version: {version}")
    print(f"   Git Version: {server_info.get('gitVersion', 'Unknown')}")
    
    # 保存版本信息
    with open("mongodb_version.txt", "w") as f:
        f.write(f"MongoDB Version: {version}\n")
        f.write(f"Git Version: {server_info.get('gitVersion', 'Unknown')}\n")
        f.write(f"\nFull Info:\n")
        for key, value in server_info.items():
            f.write(f"{key}: {value}\n")
    
    client.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")

# ============================================================================
# PostgreSQL 版本检测
# ============================================================================
print("\n[4] PostgreSQL Version Detection (Port 5432)")
print("-"*80)

try:
    import psycopg2
    
    # PostgreSQL需要认证，尝试连接会失败，但错误信息可能包含版本
    try:
        conn = psycopg2.connect(
            host=target,
            port=5432,
            user='postgres',
            password='',
            connect_timeout=3
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT version()")
        version = cursor.fetchone()[0]
        print(f"✅ PostgreSQL Version: {version}")
        
        # 保存版本信息
        with open("postgresql_version.txt", "w") as f:
            f.write(f"PostgreSQL Version: {version}\n")
        
        conn.close()
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Authentication failed: {error_msg[:200]}")
        
        # 有时错误信息会包含版本
        if "server" in error_msg.lower():
            print(f"   (Error message may contain version info)")
    
except ImportError:
    print(f"❌ psycopg2 not installed")

# ============================================================================
# Nginx 版本检测
# ============================================================================
print("\n[5] Nginx Version Detection (Port 80)")
print("-"*80)

try:
    import requests
    
    response = requests.get(f"http://{target}", timeout=5)
    server = response.headers.get('Server', 'Unknown')
    
    print(f"✅ Server Header: {server}")
    
    # 保存版本信息
    with open("nginx_version.txt", "w") as f:
        f.write(f"Server: {server}\n")
        f.write(f"\nAll Headers:\n")
        for key, value in response.headers.items():
            f.write(f"{key}: {value}\n")
    
except Exception as e:
    print(f"❌ Request failed: {e}")

print("\n" + "="*80)
print("✅ Version detection complete!")
print("="*80)
print("\nVersion files saved:")
print("  - mysql_version.txt")
print("  - redis_version.txt")
print("  - mongodb_version.txt")
print("  - postgresql_version.txt")
print("  - nginx_version.txt")
print("\nNext step: Search for CVEs based on these versions")
print("="*80)
