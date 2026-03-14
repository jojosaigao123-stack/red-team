#!/usr/bin/env python3
"""查看最近的扫描结果"""
import sqlite3

conn = sqlite3.connect('scanner.db')
cursor = conn.cursor()

# 获取最近的扫描
cursor.execute('SELECT id, target, status, vulnerabilities_found FROM scans ORDER BY id DESC LIMIT 1')
scan = cursor.fetchone()

if scan:
    scan_id, target, status, vuln_count = scan
    print(f"\n最近的扫描:")
    print(f"  ID: {scan_id}")
    print(f"  目标: {target}")
    print(f"  状态: {status}")
    print(f"  漏洞数量: {vuln_count}")
    
    # 获取漏洞详情
    cursor.execute('''
        SELECT type, severity, location, description 
        FROM vulnerabilities 
        WHERE scan_id = ? 
        ORDER BY severity DESC
    ''', (scan_id,))
    
    vulns = cursor.fetchall()
    
    if vulns:
        print(f"\n检测到的漏洞 ({len(vulns)} 个):")
        print("="*80)
        
        # 按类型分组
        vuln_types = {}
        for vuln_type, severity, location, description in vulns:
            if vuln_type not in vuln_types:
                vuln_types[vuln_type] = []
            vuln_types[vuln_type].append((severity, location, description))
        
        # 显示每种类型
        for vuln_type, items in vuln_types.items():
            print(f"\n[{vuln_type.upper()}] - {len(items)} 个")
            for severity, location, description in items[:3]:  # 只显示前3个
                print(f"  - [{severity}] {description[:60]}...")
                print(f"    位置: {location[:70]}...")
        
        # 统计
        print(f"\n漏洞类型统计:")
        for vuln_type, items in sorted(vuln_types.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"  {vuln_type}: {len(items)} 个")
    else:
        print("\n未检测到漏洞")
else:
    print("没有找到扫描记录")

conn.close()
