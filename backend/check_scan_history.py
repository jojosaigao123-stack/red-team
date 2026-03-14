#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查看扫描历史中发现的CVE
"""

import sqlite3
import json
from pathlib import Path

# 检查host_scanner数据库
host_scan_db = Path('host_scanner/scans.db')
if host_scan_db.exists():
    print("=" * 60)
    print("🔍 主机扫描历史")
    print("=" * 60)
    
    conn = sqlite3.connect(str(host_scan_db))
    cursor = conn.cursor()
    
    # 获取所有扫描记录
    cursor.execute("""
        SELECT scan_id, target, status, start_time, end_time 
        FROM scans 
        ORDER BY start_time DESC 
        LIMIT 10
    """)
    
    scans = cursor.fetchall()
    
    if scans:
        for scan in scans:
            scan_id, target, status, start_time, end_time = scan
            print(f"\n📋 扫描ID: {scan_id}")
            print(f"   目标: {target}")
            print(f"   状态: {status}")
            print(f"   时间: {start_time}")
            
            # 获取该扫描的CVE
            cursor.execute("""
                SELECT cve_id, severity, description, cvss_score
                FROM cves
                WHERE scan_id = ?
                ORDER BY cvss_score DESC
            """, (scan_id,))
            
            cves = cursor.fetchall()
            if cves:
                print(f"\n   🔥 发现的CVE ({len(cves)}个):")
                for cve in cves:
                    cve_id, severity, desc, cvss = cve
                    print(f"      - {cve_id} ({severity}) CVSS:{cvss}")
                    if desc:
                        print(f"        {desc[:80]}...")
            else:
                print("   ℹ️  未发现CVE")
    else:
        print("❌ 没有扫描历史")
    
    conn.close()
else:
    print("❌ 主机扫描数据库不存在")

print("\n" + "=" * 60)
print("📊 CVE统计")
print("=" * 60)

# 统计所有CVE
if host_scan_db.exists():
    conn = sqlite3.connect(str(host_scan_db))
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT cve_id, COUNT(*) as count
        FROM cves
        GROUP BY cve_id
        ORDER BY count DESC
    """)
    
    cve_stats = cursor.fetchall()
    if cve_stats:
        print("\n最常见的CVE:")
        for cve_id, count in cve_stats[:20]:
            print(f"  {cve_id}: {count}次")
    
    conn.close()
