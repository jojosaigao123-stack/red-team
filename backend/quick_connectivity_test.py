# -*- coding: utf-8 -*-
"""
快速连接测试 - 检查51cg1.com是否可达
"""

import socket
import time

target = "51cg1.com"
ports = [80, 443, 21, 22, 23, 25, 3306, 3389, 5432, 6379, 8080, 8443, 27017]

print("="*80)
print(f"Quick Connectivity Test - {target}")
print("="*80)

# 1. DNS解析测试
print("\n[1] DNS Resolution Test")
try:
    ip = socket.gethostbyname(target)
    print(f"✅ DNS OK: {target} -> {ip}")
except Exception as e:
    print(f"❌ DNS FAILED: {e}")
    print("\n⚠️ Cannot resolve domain. Site may be down or DNS issue.")
    exit(1)

# 2. 端口连接测试
print(f"\n[2] Port Connectivity Test")
print("-"*80)

open_ports = []
closed_ports = []

for port in ports:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((target, port))
        sock.close()
        
        if result == 0:
            print(f"✅ Port {port:5d} - OPEN")
            open_ports.append(port)
        else:
            print(f"❌ Port {port:5d} - CLOSED/FILTERED")
            closed_ports.append(port)
    except Exception as e:
        print(f"❌ Port {port:5d} - ERROR: {e}")
        closed_ports.append(port)

# 3. HTTP连接测试
print(f"\n[3] HTTP Connection Test")
try:
    import requests
    response = requests.get(f"http://{target}", timeout=5)
    print(f"✅ HTTP OK: Status {response.status_code}")
    print(f"   Server: {response.headers.get('Server', 'Unknown')}")
except Exception as e:
    print(f"❌ HTTP FAILED: {e}")

# 总结
print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print(f"Open ports: {len(open_ports)}")
print(f"Closed/Filtered ports: {len(closed_ports)}")

if open_ports:
    print(f"\n✅ Site is accessible. Open ports: {open_ports}")
    print("\n🎯 You can proceed with exploitation attacks.")
else:
    print(f"\n❌ Site is NOT accessible or all ports are filtered.")
    print("\n⚠️ Possible reasons:")
    print("   1. Site is down")
    print("   2. Firewall blocking your IP")
    print("   3. Network connectivity issue")
    print("   4. Site moved to different IP")

print("="*80)
