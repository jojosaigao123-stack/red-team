# -*- coding: utf-8 -*-
"""
使用nmap进行版本检测
"""

import subprocess
import re

target = "51cg1.com"

print("="*80)
print("🔍 NMAP VERSION SCAN - 51cg1.com")
print("="*80)
print()

ports = {
    3306: "MySQL",
    6379: "Redis",
    27017: "MongoDB",
    5432: "PostgreSQL",
    80: "HTTP",
    443: "HTTPS",
    22: "SSH",
    21: "FTP"
}

print("[*] Running nmap version detection...")
print(f"    Target: {target}")
print(f"    Ports: {', '.join(map(str, ports.keys()))}")
print()

# 构建nmap命令
port_list = ','.join(map(str, ports.keys()))
cmd = f"nmap -sV -p {port_list} {target}"

print(f"[*] Command: {cmd}")
print("-"*80)

try:
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
        timeout=120
    )
    
    output = result.stdout
    print(output)
    
    # 保存结果
    with open("nmap_version_scan.txt", "w", encoding="utf-8") as f:
        f.write(output)
    
    print("\n" + "="*80)
    print("📊 VERSION SUMMARY")
    print("="*80)
    
    # 解析版本信息
    versions = {}
    for line in output.split('\n'):
        for port, service in ports.items():
            if f"{port}/tcp" in line and "open" in line:
                # 提取版本信息
                version_match = re.search(r'open\s+\S+\s+(.+)', line)
                if version_match:
                    version_info = version_match.group(1).strip()
                    versions[service] = version_info
                    print(f"{service:15} : {version_info}")
    
    # 保存版本摘要
    with open("versions_summary.txt", "w", encoding="utf-8") as f:
        f.write("="*80 + "\n")
        f.write("VERSION SUMMARY - 51cg1.com\n")
        f.write("="*80 + "\n\n")
        for service, version in versions.items():
            f.write(f"{service:15} : {version}\n")
    
    print("\n✅ Results saved to:")
    print("   - nmap_version_scan.txt")
    print("   - versions_summary.txt")
    
except subprocess.TimeoutExpired:
    print("❌ Nmap scan timeout (>120s)")
except FileNotFoundError:
    print("❌ nmap not found. Please install nmap:")
    print("   Windows: choco install nmap")
    print("   Or download from: https://nmap.org/download.html")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*80)
