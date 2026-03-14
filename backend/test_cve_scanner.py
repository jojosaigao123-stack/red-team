#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试CVE扫描器
"""

import asyncio
from host_scanner import get_cve_scanner, ServiceInfo

async def test_cve_scanner():
    """测试CVE扫描器"""
    print("=" * 60)
    print("测试CVE扫描器")
    print("=" * 60)
    print()
    
    # 创建CVE扫描器
    scanner = get_cve_scanner()
    
    # 测试服务1: OpenSSH 7.4 (已知有CVE)
    print("测试1: OpenSSH 7.4")
    print("-" * 60)
    service1 = ServiceInfo(
        port=22,
        service_name='ssh',
        version='OpenSSH 7.4',
        product='OpenSSH',
        cpe='cpe:/a:openbsd:openssh:7.4'
    )
    
    cves1 = await scanner.scan_cves(service1)
    print(f"发现 {len(cves1)} 个CVE")
    
    if cves1:
        for i, cve in enumerate(cves1[:5], 1):  # 只显示前5个
            print(f"\n  [{i}] {cve.cve_id}")
            print(f"      CVSS: {cve.cvss_score} ({cve.severity})")
            print(f"      描述: {cve.description[:100]}...")
            if cve.exploits_available:
                print(f"      ⚠️  Exploit可用!")
    
    risk1 = scanner.calculate_risk_score(cves1)
    print(f"\n风险评分: {risk1:.2f}/10.0")
    print()
    
    # 测试服务2: Apache 2.4.41
    print("测试2: Apache 2.4.41")
    print("-" * 60)
    service2 = ServiceInfo(
        port=80,
        service_name='http',
        version='Apache httpd 2.4.41',
        product='Apache',
    )
    
    cves2 = await scanner.scan_cves(service2)
    print(f"发现 {len(cves2)} 个CVE")
    
    if cves2:
        for i, cve in enumerate(cves2[:3], 1):  # 只显示前3个
            print(f"\n  [{i}] {cve.cve_id}")
            print(f"      CVSS: {cve.cvss_score} ({cve.severity})")
            print(f"      描述: {cve.description[:100]}...")
    
    risk2 = scanner.calculate_risk_score(cves2)
    print(f"\n风险评分: {risk2:.2f}/10.0")
    print()
    
    # 测试服务3: MySQL 8.0.40
    print("测试3: MySQL 8.0.40")
    print("-" * 60)
    service3 = ServiceInfo(
        port=3306,
        service_name='mysql',
        version='MySQL 8.0.40',
        product='MySQL',
    )
    
    cves3 = await scanner.scan_cves(service3)
    print(f"发现 {len(cves3)} 个CVE")
    
    if cves3:
        for i, cve in enumerate(cves3[:3], 1):
            print(f"\n  [{i}] {cve.cve_id}")
            print(f"      CVSS: {cve.cvss_score} ({cve.severity})")
    
    risk3 = scanner.calculate_risk_score(cves3)
    print(f"\n风险评分: {risk3:.2f}/10.0")
    print()
    
    # 关闭会话
    await scanner.close()
    
    print("=" * 60)
    print("测试完成!")
    print("=" * 60)
    print()
    print("注意:")
    print("- CVE查询需要网络连接到NVD API")
    print("- 首次查询会较慢，后续会使用缓存")
    print("- 缓存文件位于: backend/cache/cve/")
    print()

if __name__ == '__main__':
    asyncio.run(test_cve_scanner())
