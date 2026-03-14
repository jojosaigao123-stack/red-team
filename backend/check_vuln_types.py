#!/usr/bin/env python3
"""检查扫描中检测到的漏洞类型"""
import sqlite3

conn = sqlite3.connect('scanner.db')
cursor = conn.cursor()

# 获取最近的扫描
cursor.execute('SELECT id, target FROM scans ORDER BY id DESC LIMIT 1')
scan = cursor.fetchone()

if scan:
    scan_id, target = scan
    print(f"扫描 #{scan_id}: {target}\n")
    
    # 获取所有漏洞类型及数量
    cursor.execute('''
        SELECT type, COUNT(*) as count
        FROM vulnerabilities 
        WHERE scan_id = ? 
        GROUP BY type
        ORDER BY count DESC
    ''', (scan_id,))
    
    types = cursor.fetchall()
    
    print("检测到的漏洞类型:")
    print("="*50)
    for vuln_type, count in types:
        print(f"  {vuln_type}: {count} 个")
    
    print("\n期望的7种漏洞类型:")
    print("="*50)
    expected = ['sqli', 'xss', 'path_traversal', 'csrf', 'xxe', 'file_upload', 'info_disclosure']
    for exp_type in expected:
        found = any(t[0] == exp_type for t in types)
        status = "✅" if found else "❌"
        print(f"  {status} {exp_type}")

conn.close()
