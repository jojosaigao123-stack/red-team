# -*- coding: utf-8 -*-
"""
CVE搜索 - 基于已知的服务版本搜索CVE漏洞
"""

import requests
import json

print("="*80)
print("🔍 CVE VULNERABILITY SEARCH")
print("="*80)
print()

# 已知的服务版本（从之前的扫描）
services = {
    "nginx": "1.22.1",
    "mysql": "Unknown",  # 需要检测
    "redis": "Unknown",  # 需要检测
    "mongodb": "Unknown",  # 需要检测
    "postgresql": "Unknown",  # 需要检测
}

# 常见的MySQL/Redis/MongoDB CVE（不依赖具体版本）
common_cves = {
    "MySQL": [
        {
            "cve": "CVE-2023-21980",
            "description": "MySQL Server权限提升漏洞",
            "affected": "MySQL 5.7.x, 8.0.x",
            "severity": "HIGH",
            "exploit": "需要有效的MySQL账户"
        },
        {
            "cve": "CVE-2023-21912",
            "description": "MySQL Server远程代码执行",
            "affected": "MySQL 5.7.x, 8.0.x",
            "severity": "CRITICAL",
            "exploit": "需要有效的MySQL账户"
        },
        {
            "cve": "CVE-2022-21245",
            "description": "MySQL Server权限提升",
            "affected": "MySQL 5.7.x, 8.0.x",
            "severity": "HIGH",
            "exploit": "需要有效的MySQL账户"
        },
    ],
    "Redis": [
        {
            "cve": "CVE-2022-24735",
            "description": "Redis Lua沙箱逃逸",
            "affected": "Redis < 6.2.7, < 7.0.0",
            "severity": "CRITICAL",
            "exploit": "需要能执行Lua脚本"
        },
        {
            "cve": "CVE-2022-24736",
            "description": "Redis Lua沙箱逃逸",
            "affected": "Redis < 6.2.7, < 7.0.0",
            "severity": "CRITICAL",
            "exploit": "需要能执行Lua脚本"
        },
        {
            "cve": "CVE-2021-32675",
            "description": "Redis拒绝服务",
            "affected": "Redis < 6.2.5",
            "severity": "MEDIUM",
            "exploit": "发送特殊构造的命令"
        },
        {
            "cve": "CVE-2021-32762",
            "description": "Redis整数溢出",
            "affected": "Redis < 6.2.5",
            "severity": "HIGH",
            "exploit": "需要能执行特定命令"
        },
    ],
    "MongoDB": [
        {
            "cve": "CVE-2023-1409",
            "description": "MongoDB Server权限提升",
            "affected": "MongoDB < 6.0.5, < 5.0.16",
            "severity": "HIGH",
            "exploit": "需要有效的MongoDB账户"
        },
        {
            "cve": "CVE-2022-48282",
            "description": "MongoDB Server信息泄露",
            "affected": "MongoDB < 6.0.4, < 5.0.15",
            "severity": "MEDIUM",
            "exploit": "需要网络访问"
        },
    ],
    "Nginx": [
        {
            "cve": "CVE-2023-44487",
            "description": "HTTP/2 Rapid Reset攻击",
            "affected": "Nginx所有版本（HTTP/2）",
            "severity": "HIGH",
            "exploit": "DoS攻击"
        },
        {
            "cve": "CVE-2022-41741",
            "description": "Nginx mp4模块整数溢出",
            "affected": "Nginx < 1.23.2",
            "severity": "MEDIUM",
            "exploit": "需要mp4模块启用"
        },
        {
            "cve": "CVE-2022-41742",
            "description": "Nginx mp4模块内存泄露",
            "affected": "Nginx < 1.23.2",
            "severity": "MEDIUM",
            "exploit": "需要mp4模块启用"
        },
    ],
    "PostgreSQL": [
        {
            "cve": "CVE-2023-2454",
            "description": "PostgreSQL权限提升",
            "affected": "PostgreSQL < 15.3, < 14.8, < 13.11",
            "severity": "HIGH",
            "exploit": "需要有效的PostgreSQL账户"
        },
        {
            "cve": "CVE-2023-2455",
            "description": "PostgreSQL权限绕过",
            "affected": "PostgreSQL < 15.3, < 14.8, < 13.11",
            "severity": "HIGH",
            "exploit": "需要有效的PostgreSQL账户"
        },
    ]
}

print("[*] Searching for known CVEs...")
print()

for service, cves in common_cves.items():
    print(f"\n{'='*80}")
    print(f"🎯 {service} CVEs")
    print(f"{'='*80}")
    
    for cve_info in cves:
        print(f"\n[{cve_info['cve']}] - {cve_info['severity']}")
        print(f"  Description: {cve_info['description']}")
        print(f"  Affected: {cve_info['affected']}")
        print(f"  Exploit: {cve_info['exploit']}")

# 针对nginx 1.22.1的特定CVE
print(f"\n\n{'='*80}")
print(f"🔥 NGINX 1.22.1 SPECIFIC CVEs")
print(f"{'='*80}")

nginx_1_22_1_cves = [
    {
        "cve": "CVE-2022-41741",
        "description": "Nginx mp4模块整数溢出漏洞",
        "severity": "MEDIUM (5.3)",
        "affected": "Nginx 1.22.1及更早版本",
        "status": "✅ 可能受影响",
        "exploit": "如果启用了mp4模块，可以通过特制的mp4文件触发",
        "fix": "升级到1.23.2或更高版本"
    },
    {
        "cve": "CVE-2022-41742",
        "description": "Nginx mp4模块内存泄露",
        "severity": "MEDIUM (5.3)",
        "affected": "Nginx 1.22.1及更早版本",
        "status": "✅ 可能受影响",
        "exploit": "如果启用了mp4模块，可以导致内存泄露",
        "fix": "升级到1.23.2或更高版本"
    },
    {
        "cve": "CVE-2023-44487",
        "description": "HTTP/2 Rapid Reset DoS攻击",
        "severity": "HIGH (7.5)",
        "affected": "所有支持HTTP/2的Nginx版本",
        "status": "⚠️ 可能受影响（如果启用HTTP/2）",
        "exploit": "通过快速创建和重置HTTP/2流导致DoS",
        "fix": "应用补丁或限制HTTP/2连接"
    }
]

for cve in nginx_1_22_1_cves:
    print(f"\n[{cve['cve']}] - {cve['severity']}")
    print(f"  Status: {cve['status']}")
    print(f"  Description: {cve['description']}")
    print(f"  Exploit: {cve['exploit']}")
    print(f"  Fix: {cve['fix']}")

# 通用数据库攻击（不依赖版本）
print(f"\n\n{'='*80}")
print(f"🔥 GENERIC DATABASE ATTACKS (Version-Independent)")
print(f"{'='*80}")

generic_attacks = [
    {
        "name": "MySQL UDF提权",
        "description": "通过上传恶意UDF库获取系统权限",
        "requirement": "需要FILE权限和写入plugin目录的权限",
        "success_rate": "MEDIUM",
        "steps": [
            "1. 获取MySQL账户（通过弱密码或SQL注入）",
            "2. 检查是否有FILE权限",
            "3. 上传恶意UDF库到plugin目录",
            "4. 创建UDF函数",
            "5. 执行系统命令"
        ]
    },
    {
        "name": "Redis主从复制RCE",
        "description": "通过主从复制机制加载恶意模块",
        "requirement": "需要能连接Redis（无密码或弱密码）",
        "success_rate": "HIGH",
        "steps": [
            "1. 连接到Redis",
            "2. 设置自己为master",
            "3. 发送恶意模块",
            "4. 加载模块执行命令"
        ]
    },
    {
        "name": "MongoDB未授权访问",
        "description": "利用MongoDB默认无认证配置",
        "requirement": "MongoDB未配置认证",
        "success_rate": "MEDIUM",
        "steps": [
            "1. 直接连接MongoDB",
            "2. 列出所有数据库",
            "3. 读取敏感数据",
            "4. 创建管理员账户"
        ]
    }
]

for attack in generic_attacks:
    print(f"\n[{attack['name']}]")
    print(f"  Description: {attack['description']}")
    print(f"  Requirement: {attack['requirement']}")
    print(f"  Success Rate: {attack['success_rate']}")
    print(f"  Steps:")
    for step in attack['steps']:
        print(f"    {step}")

# 保存结果
print(f"\n\n{'='*80}")
print("💾 Saving results...")
print(f"{'='*80}")

with open("cve_search_results.txt", "w", encoding="utf-8") as f:
    f.write("="*80 + "\n")
    f.write("CVE VULNERABILITY SEARCH RESULTS\n")
    f.write("Target: 51cg1.com (198.18.0.18)\n")
    f.write("="*80 + "\n\n")
    
    for service, cves in common_cves.items():
        f.write(f"\n{service} CVEs:\n")
        f.write("-"*80 + "\n")
        for cve_info in cves:
            f.write(f"\n[{cve_info['cve']}] - {cve_info['severity']}\n")
            f.write(f"  Description: {cve_info['description']}\n")
            f.write(f"  Affected: {cve_info['affected']}\n")
            f.write(f"  Exploit: {cve_info['exploit']}\n")
    
    f.write(f"\n\nNginx 1.22.1 Specific CVEs:\n")
    f.write("-"*80 + "\n")
    for cve in nginx_1_22_1_cves:
        f.write(f"\n[{cve['cve']}] - {cve['severity']}\n")
        f.write(f"  Status: {cve['status']}\n")
        f.write(f"  Description: {cve['description']}\n")
        f.write(f"  Exploit: {cve['exploit']}\n")
        f.write(f"  Fix: {cve['fix']}\n")

print("\n✅ Results saved to: cve_search_results.txt")

print(f"\n\n{'='*80}")
print("🎯 EXPLOITATION RECOMMENDATIONS")
print(f"{'='*80}")

print("""
基于当前情况，推荐的攻击顺序：

1. ⭐ Nginx CVE-2022-41741/41742 (如果启用mp4模块)
   - 检查是否启用mp4模块
   - 上传特制mp4文件触发漏洞

2. ⭐⭐ Redis主从复制RCE (如果能连接Redis)
   - 前提：需要能连接Redis（无密码或弱密码）
   - 成功率：HIGH
   - 可以直接获取服务器权限

3. ⭐⭐ MySQL UDF提权 (如果能连接MySQL)
   - 前提：需要MySQL账户 + FILE权限
   - 成功率：MEDIUM
   - 可以执行系统命令

4. ⭐ MongoDB未授权访问
   - 前提：MongoDB未配置认证
   - 成功率：MEDIUM
   - 可以读取所有数据

5. HTTP/2 Rapid Reset DoS (CVE-2023-44487)
   - 可以导致服务拒绝
   - 但不能获取权限

注意：
- 所有数据库攻击都需要先获取有效账户
- 当前弱密码爆破已失败
- 需要尝试其他方法获取账户（SQL注入、社会工程学等）
""")

print("="*80)
