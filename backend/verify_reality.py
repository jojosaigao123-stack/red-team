# -*- coding: utf-8 -*-
"""
验证真实情况 - 不要再幻觉了
"""
import requests
import socket

print("="*80)
print("验证真实情况")
print("="*80)

# 1. 验证admin页面
print("\n[1] 验证admin页面")
try:
    r = requests.get("http://51cg1.com/admin", timeout=5)
    print(f"http://51cg1.com/admin")
    print(f"状态码: {r.status_code}")
    print(f"内容长度: {len(r.text)}")
    if r.status_code == 404:
        print("❌ admin页面不存在（404）")
    elif r.status_code == 200:
        print("✅ admin页面存在")
except Exception as e:
    print(f"错误: {e}")

# 2. 验证子域名
print("\n[2] 验证子域名")
subdomains = [
    'www', 'admin', 'test', 'dev', 'staging', 'api', 
    'blog', 'mail', 'ftp', 'upload'
]

found_subdomains = []

for sub in subdomains:
    hostname = f"{sub}.51cg1.com"
    try:
        ip = socket.gethostbyname(hostname)
        print(f"✅ {hostname} -> {ip}")
        found_subdomains.append((hostname, ip))
    except socket.gaierror:
        print(f"❌ {hostname} - 不存在")

print(f"\n实际发现的子域名数量: {len(found_subdomains)}")

# 3. 测试这些子域名是否可访问
print("\n[3] 测试子域名HTTP访问")
for hostname, ip in found_subdomains:
    try:
        r = requests.get(f"http://{hostname}", timeout=3)
        print(f"✅ {hostname}: {r.status_code} ({len(r.text)} bytes)")
    except Exception as e:
        print(f"❌ {hostname}: {e}")

print("\n" + "="*80)
print("真实情况总结")
print("="*80)
