# -*- coding: utf-8 -*-
"""
深度版本检测 - 使用多种方法检测MySQL和Redis版本
"""

import socket
import struct
import time

target = "198.18.0.18"

print("="*80)
print("🔍 DEEP VERSION DETECTION")
print("="*80)
print()

# ============================================================================
# MySQL 版本检测 - 多种方法
# ============================================================================
print("[1] MySQL Version Detection (Port 3306)")
print("-"*80)

# 方法1: 直接连接读取握手包
print("\n[Method 1] Reading MySQL handshake packet...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)
    sock.connect((target, 3306))
    print("✅ Connected to MySQL")
    
    # 读取初始握手包
    data = sock.recv(1024)
    
    if len(data) > 0:
        print(f"✅ Received {len(data)} bytes")
        print(f"   Raw data (hex): {data[:50].hex()}")
        
        # MySQL握手包格式分析
        # Byte 0-3: packet length + sequence id
        # Byte 4: protocol version
        # Byte 5+: server version (null-terminated)
        
        if len(data) > 5:
            protocol_version = data[4]
            print(f"   Protocol version: {protocol_version}")
            
            # 查找版本字符串（从第5字节开始，到第一个\x00）
            version_start = 5
            version_end = data.find(b'\x00', version_start)
            
            if version_end > version_start:
                version = data[version_start:version_end].decode('utf-8', errors='ignore')
                print(f"\n   🔥 MySQL Version: {version}")
                
                # 保存版本
                with open("mysql_version_detected.txt", "w") as f:
                    f.write(f"MySQL Version: {version}\n")
                    f.write(f"Detection Method: Handshake packet\n")
                    f.write(f"Raw data: {data[:100].hex()}\n")
            else:
                print(f"   ❌ Cannot find version string")
                print(f"   Full data: {data[:200]}")
    else:
        print("❌ No data received")
    
    sock.close()
    
except socket.timeout:
    print("❌ Connection timeout")
except Exception as e:
    print(f"❌ Error: {e}")

# 方法2: 尝试错误消息获取版本
print("\n[Method 2] Triggering error message...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    sock.connect((target, 3306))
    
    # 发送无效的MySQL协议包
    sock.send(b'\x00\x00\x00\x00')
    time.sleep(0.5)
    
    response = sock.recv(1024)
    if response:
        print(f"   Response: {response[:200]}")
        # 错误消息可能包含版本信息
        if b'mysql' in response.lower() or b'mariadb' in response.lower():
            print(f"   ⚠️ Response may contain version info")
    
    sock.close()
except Exception as e:
    print(f"   Error: {e}")

# ============================================================================
# Redis 版本检测 - 多种方法
# ============================================================================
print("\n\n[2] Redis Version Detection (Port 6379)")
print("-"*80)

def send_redis_raw(sock, data):
    """发送原始数据到Redis"""
    sock.send(data)
    time.sleep(0.5)
    try:
        return sock.recv(4096)
    except:
        return b""

# 方法1: 发送INFO命令（RESP协议）
print("\n[Method 1] Sending INFO command (RESP protocol)...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)
    sock.connect((target, 6379))
    print("✅ Connected to Redis")
    
    # RESP协议: *1\r\n$4\r\nINFO\r\n
    info_cmd = b"*1\r\n$4\r\nINFO\r\n"
    sock.send(info_cmd)
    time.sleep(1)
    
    response = sock.recv(8192).decode('utf-8', errors='ignore')
    
    if response:
        print(f"✅ Received response ({len(response)} bytes)")
        
        # 查找版本信息
        if 'redis_version' in response:
            import re
            version_match = re.search(r'redis_version:(\S+)', response)
            if version_match:
                version = version_match.group(1)
                print(f"\n   🔥 Redis Version: {version}")
                
                # 提取更多信息
                os_match = re.search(r'os:(\S+)', response)
                arch_match = re.search(r'arch_bits:(\d+)', response)
                mode_match = re.search(r'redis_mode:(\S+)', response)
                
                print(f"   OS: {os_match.group(1) if os_match else 'Unknown'}")
                print(f"   Architecture: {arch_match.group(1) if arch_match else 'Unknown'}-bit")
                print(f"   Mode: {mode_match.group(1) if mode_match else 'Unknown'}")
                
                # 保存版本
                with open("redis_version_detected.txt", "w") as f:
                    f.write(f"Redis Version: {version}\n")
                    f.write(f"Detection Method: INFO command\n")
                    f.write(f"\nFull INFO:\n{response}\n")
        else:
            print(f"   ❌ No version info in response")
            print(f"   Response preview: {response[:200]}")
    else:
        print("❌ No response received")
    
    sock.close()
    
except socket.timeout:
    print("❌ Connection timeout")
    print("   Redis可能配置了protected-mode或需要密码")
except Exception as e:
    print(f"❌ Error: {e}")

# 方法2: 发送PING命令测试
print("\n[Method 2] Sending PING command...")
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    sock.connect((target, 6379))
    
    # RESP协议: *1\r\n$4\r\nPING\r\n
    ping_cmd = b"*1\r\n$4\r\nPING\r\n"
    response = send_redis_raw(sock, ping_cmd)
    
    if response:
        print(f"   PING response: {response[:100]}")
        if b'+PONG' in response:
            print(f"   ✅ Redis响应正常（无密码）")
        elif b'-NOAUTH' in response:
            print(f"   ⚠️ Redis需要密码认证")
        elif b'-ERR' in response:
            print(f"   ⚠️ Redis返回错误")
    
    sock.close()
except Exception as e:
    print(f"   Error: {e}")

# 方法3: 尝试其他命令
print("\n[Method 3] Trying other commands...")
commands = [
    (b"*1\r\n$4\r\nINFO\r\n", "INFO"),
    (b"*2\r\n$4\r\nINFO\r\n$6\r\nserver\r\n", "INFO server"),
    (b"*1\r\n$7\r\nCOMMAND\r\n", "COMMAND"),
]

for cmd, name in commands:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect((target, 6379))
        
        response = send_redis_raw(sock, cmd)
        if response and len(response) > 10:
            print(f"   {name}: Got {len(response)} bytes")
            if b'redis_version' in response:
                print(f"      ✅ Contains version info!")
        
        sock.close()
    except:
        pass

# ============================================================================
# MongoDB 版本检测
# ============================================================================
print("\n\n[3] MongoDB Version Detection (Port 27017)")
print("-"*80)

try:
    from pymongo import MongoClient
    
    print("[Method 1] Using pymongo...")
    client = MongoClient(
        target,
        27017,
        serverSelectionTimeoutMS=10000,
        connectTimeoutMS=10000
    )
    
    # 获取服务器信息
    server_info = client.server_info()
    version = server_info.get('version', 'Unknown')
    
    print(f"✅ MongoDB Version: {version}")
    print(f"   Git Version: {server_info.get('gitVersion', 'Unknown')}")
    print(f"   OpenSSL: {server_info.get('openssl', {}).get('running', 'Unknown')}")
    
    # 保存版本
    with open("mongodb_version_detected.txt", "w") as f:
        f.write(f"MongoDB Version: {version}\n")
        f.write(f"Detection Method: server_info()\n")
        for key, value in server_info.items():
            f.write(f"{key}: {value}\n")
    
    client.close()
    
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*80)
print("📊 DETECTION SUMMARY")
print("="*80)
print("""
检测结果:
- MySQL: 检查 mysql_version_detected.txt
- Redis: 检查 redis_version_detected.txt  
- MongoDB: 检查 mongodb_version_detected.txt

如果检测失败:
- MySQL: 可能绑定到localhost或配置了skip-networking
- Redis: 可能配置了protected-mode或需要密码
- MongoDB: 可能配置了认证或绑定到localhost
""")
print("="*80)
