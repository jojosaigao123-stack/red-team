#!/usr/bin/env python3
"""
调试 CVE 检测问题
"""

import re
from vuln_rules_improved import ImprovedVulnRuleEngine

# 模拟实际的响应头
headers = {
    'Server': 'nginx/1.19.0',
    'X-Powered-By': 'PHP/5.6.40-38+ubuntu20.04.1+deb.sury.org+1'
}

# 创建检测引擎
engine = ImprovedVulnRuleEngine()

# 测试 URL
url = "http://testphp.vulnweb.com/"
html = "<html><body>Test</body></html>"

print("=" * 60)
print("CVE 检测调试")
print("=" * 60)

# 转换为小写
h = {k.lower(): v for k, v in headers.items()}
server = h.get('server', '').lower()
powered_by = h.get('x-powered-by', '').lower()

print(f"\n响应头:")
print(f"  Server: {server}")
print(f"  X-Powered-By: {powered_by}")

print(f"\n开始遍历 CVE 数据库...")

# 遍历 CVE 数据库
for tech_name, cve_list in engine.cve_database.items():
    print(f"\n技术栈: {tech_name}")
    print(f"  CVE 数量: {len(cve_list)}")
    
    # 检查是否在响应头中
    in_server = tech_name.lower() in server
    in_powered_by = tech_name.lower() in powered_by
    
    print(f"  在 Server 头中: {in_server}")
    print(f"  在 X-Powered-By 头中: {in_powered_by}")
    
    if in_server or in_powered_by:
        print(f"  ✓ 技术栈匹配!")
        
        # 检查每个 CVE
        for cve_entry in cve_list:
            if 'version_lt' in cve_entry:
                version_lt = cve_entry['version_lt']
                cve_id = cve_entry['cve']
                
                print(f"\n    检查 {cve_id}:")
                print(f"      版本阈值: < {version_lt}")
                
                # 尝试从 Server 头提取版本
                if in_server:
                    pattern = rf'{re.escape(tech_name)}/(\d+\.\d+(?:\.\d+)?)'
                    match = re.search(pattern, server, re.I)
                    if match:
                        current_version = match.group(1)
                        print(f"      从 Server 提取版本: {current_version}")
                
                # 尝试从 X-Powered-By 头提取版本
                if in_powered_by:
                    pattern = rf'{re.escape(tech_name)}/(\d+\.\d+(?:\.\d+)?)'
                    print(f"      正则表达式: {pattern}")
                    match = re.search(pattern, powered_by, re.I)
                    if match:
                        current_version = match.group(1)
                        print(f"      从 X-Powered-By 提取版本: {current_version}")
                        
                        # 比较版本
                        parts1 = [int(x) for x in current_version.split('.')]
                        parts2 = [int(x) for x in version_lt.split('.')]
                        
                        # 补齐长度
                        max_len = max(len(parts1), len(parts2))
                        parts1.extend([0] * (max_len - len(parts1)))
                        parts2.extend([0] * (max_len - len(parts2)))
                        
                        # 比较
                        result = 0
                        for p1, p2 in zip(parts1, parts2):
                            if p1 < p2:
                                result = -1
                                break
                            elif p1 > p2:
                                result = 1
                                break
                        
                        if result < 0:
                            print(f"      ✓ 版本匹配! {current_version} < {version_lt}")
                            print(f"      应该报告: {cve_entry['desc']}")
                        else:
                            print(f"      ✗ 版本不匹配: {current_version} >= {version_lt}")
                    else:
                        print(f"      ✗ 无法提取版本号")

print("\n" + "=" * 60)
print("实际执行 CVE 检测:")
print("=" * 60)

# 执行实际的 CVE 检测
vulns = engine._check_cve_accurate(url, html, headers, tech_stack=None)

print(f"\n检测到 {len(vulns)} 个 CVE:")
for vuln in vulns:
    print(f"  - {vuln.cve_id}: {vuln.description}")
    print(f"    严重程度: {vuln.severity}")
    print(f"    检测方式: {vuln.payload}")
