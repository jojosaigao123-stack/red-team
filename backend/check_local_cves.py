#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查看本机扫描发现的CVE漏洞
"""

import sqlite3
import json

def check_local_cves():
    """查看本机扫描的CVE"""
    try:
        conn = sqlite3.connect('scanner.db')
        cursor = conn.cursor()
        
        # 获取最近的扫描记录
        cursor.execute('SELECT target, scan_data, scan_time FROM scan_history ORDER BY scan_time DESC LIMIT 5')
        results = cursor.fetchall()
        
        if not results:
            print("❌ 没有找到扫描记录")
            return
        
        print("=" * 80)
        print("📋 本机扫描历史记录")
        print("=" * 80)
        
        for i, (target, scan_data, scan_time) in enumerate(results, 1):
            print(f"\n{i}. 目标: {target}")
            print(f"   时间: {scan_time}")
            
            try:
                data = json.loads(scan_data)
                cves = data.get('cves', [])
                
                if cves:
                    print(f"   发现 {len(cves)} 个CVE:")
                    for cve in cves[:20]:  # 显示前20个
                        cve_id = cve.get('cve_id', 'Unknown')
                        title = cve.get('title', 'No title')
                        severity = cve.get('severity', 'Unknown')
                        print(f"      - {cve_id}: {title} [{severity}]")
                else:
                    print("   未发现CVE")
                    
            except Exception as e:
                print(f"   解析数据失败: {e}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    check_local_cves()
