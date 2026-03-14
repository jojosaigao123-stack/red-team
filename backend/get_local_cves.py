#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
获取本机扫描出的CVE
"""

import sqlite3
import json

def get_latest_scan_cves():
    """获取最新扫描的CVE"""
    conn = sqlite3.connect('backend/scanner.db')
    cursor = conn.cursor()
    
    # 获取最新的扫描记录
    cursor.execute("""
        SELECT id, target, timestamp, cves 
        FROM scan_results 
        WHERE target = '127.0.0.1' 
        ORDER BY timestamp DESC 
        LIMIT 1
    """)
    
    result = cursor.fetchone()
    
    if result:
        scan_id, target, timestamp, cves_json = result
        cves = json.loads(cves_json) if cves_json else []
        
        print(f"扫描ID: {scan_id}")
        print(f"目标: {target}")
        print(f"时间: {timestamp}")
        print(f"\n发现的CVE ({len(cves)}个):")
        print("=" * 80)
        
        for cve in cves:
            print(f"\nCVE ID: {cve.get('cve_id', 'Unknown')}")
            print(f"描述: {cve.get('description', 'N/A')}")
            print(f"严重程度: {cve.get('severity', 'N/A')}")
            print(f"CVSS: {cve.get('cvss_score', 'N/A')}")
        
        conn.close()
        return cves
    else:
        print("未找到127.0.0.1的扫描记录")
        conn.close()
        return []

if __name__ == "__main__":
    cves = get_latest_scan_cves()
    
    if cves:
        print(f"\n" + "=" * 80)
        print(f"总共发现 {len(cves)} 个CVE")
        print(f"现在可以使用这些CVE进行exploit测试")
