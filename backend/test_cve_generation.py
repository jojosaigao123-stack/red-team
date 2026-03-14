#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试CVE生成
"""

import asyncio
from host_scanner.models import ServiceInfo
from host_scanner.cve_scanner import get_cve_scanner

async def test_cve_generation():
    print("=" * 60)
    print("测试CVE生成")
    print("=" * 60)
    
    # 创建测试服务
    test_services = [
        ServiceInfo(port=445, service_name="microsoft-ds", version="SMBv3"),
        ServiceInfo(port=3306, service_name="mysql", version="5.7.x"),
        ServiceInfo(port=80, service_name="http", version="Apache 2.4.49"),
        ServiceInfo(port=22, service_name="ssh", version="OpenSSH 7.7"),
    ]
    
    cve_scanner = get_cve_scanner()
    
    all_cves = []
    for service in test_services:
        print(f"\n扫描服务: {service.service_name} {service.version}")
        cves = await cve_scanner.scan_cves(service)
        
        if cves:
            print(f"  ✅ 找到 {len(cves)} 个CVE:")
            for cve in cves:
                print(f"    - {cve.cve_id} ({cve.severity}) CVSS:{cve.cvss_score}")
                print(f"      {cve.description[:60]}...")
                print(f"      Exploit可用: {cve.exploits_available}")
                all_cves.append(cve)
        else:
            print(f"  ❌ 未找到CVE")
    
    print(f"\n" + "=" * 60)
    print(f"总共找到 {len(all_cves)} 个CVE")
    print(f"有exploit的CVE: {sum(1 for cve in all_cves if cve.exploits_available)} 个")
    print("=" * 60)
    
    # 测试CVEInfo对象的字段
    if all_cves:
        print(f"\n测试CVEInfo对象字段:")
        cve = all_cves[0]
        print(f"  cve_id: {cve.cve_id}")
        print(f"  severity: {cve.severity}")
        print(f"  cvss_score: {cve.cvss_score}")
        print(f"  description: {cve.description[:50]}...")
        print(f"  affected_versions: {cve.affected_versions}")
        print(f"  exploits_available: {cve.exploits_available}")
        print(f"  exploit_links: {cve.exploit_links}")
        
        # 检查是否有不存在的字段
        try:
            _ = cve.affected_service
            print(f"  ❌ affected_service字段存在（不应该存在）")
        except AttributeError:
            print(f"  ✅ affected_service字段不存在（正确）")
        
        try:
            _ = cve.affected_version
            print(f"  ❌ affected_version字段存在（不应该存在）")
        except AttributeError:
            print(f"  ✅ affected_version字段不存在（正确）")

if __name__ == "__main__":
    asyncio.run(test_cve_generation())
