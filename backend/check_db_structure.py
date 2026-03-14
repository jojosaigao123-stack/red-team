#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查看数据库结构和最近的扫描记录
"""

import sqlite3
import json

def check_db():
    """查看数据库"""
    try:
        conn = sqlite3.connect('scanner.db')
        cursor = conn.cursor()
        
        # 查看所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("=" * 80)
        print("📊 数据库表:")
        print("=" * 80)
        for table in tables:
            print(f"  - {table[0]}")
        
        # 查看host_scans表
        if any('host_scans' in t for t in tables):
            print("\n" + "=" * 80)
            print("📋 最近的主机扫描记录:")
            print("=" * 80)
            
            cursor.execute('SELECT id, target, scan_time FROM host_scans ORDER BY scan_time DESC LIMIT 5')
            scans = cursor.fetchall()
            
            for scan_id, target, scan_time in scans:
                print(f"\nID: {scan_id}")
                print(f"目标: {target}")
                print(f"时间: {scan_time}")
                
                # 查看这次扫描的CVE
                cursor.execute('SELECT cve_id, title, severity FROM host_cves WHERE scan_id = ?', (scan_id,))
                cves = cursor.fetchall()
                
                if cves:
                    print(f"发现 {len(cves)} 个CVE:")
                    for cve_id, title, severity in cves[:10]:
                        print(f"  - {cve_id}: {title} [{severity}]")
                else:
                    print("未发现CVE")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_db()
