#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试本地CVE数据库
"""

import asyncio
from host_scanner.local_cve_db import query_local_cve, LOCAL_CVE_DATABASE

def test_local_cve_db():
    """测试本地CVE数据库"""
    print("=" * 60)
    print("测试本地CVE数据库")
    print("=" * 60)
    
    # 显示数据库内容
    print(f"\n本地CVE数据库包含 {len(LOCAL_CVE_DATABASE)} 个服务:")
    for service, cves in LOCAL_CVE_DATABASE.items():
        print(f"  - {service}: {len(cves)} 个CVE")
    
    # 测试查询
    print("\n" + "=" * 60)
    print("测试查询")
    print("=" * 60)
    
    test_services = [
        ("microsoft-ds", None),
        ("msrpc", None),
        ("http", None),
        ("ssh", None),
        ("mysql", None),
        ("redis", None),
    ]
    
    for service_name, version in test_services:
        print(f"\n查询服务: {service_name}")
        cves = query_local_cve(service_name, version)
        
        if cves:
            print(f"  ✅ 找到 {len(cves)} 个CVE:")
            for cve in cves:
                print(f"    - {cve.cve_id} ({cve.severity}) CVSS:{cve.cvss_score}")
                print(f"      {cve.description[:80]}...")
                if cve.exploits_available:
                    print(f"      ⚠️  有可用exploit")
        else:
            print(f"  ❌ 未找到CVE")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_local_cve_db()
