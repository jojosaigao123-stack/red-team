#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试API返回的CVE数据
"""

import asyncio
import aiohttp

async def test_api():
    # 获取最近的扫描ID
    async with aiohttp.ClientSession() as session:
        # 先获取扫描列表，找到最新的主机扫描
        print("正在查找最新的扫描...")
        
        # 直接测试一个已知的扫描ID（从日志中看到的）
        scan_id = "830a0bdf610fba11"
        
        url = f"http://localhost:8000/api/host-scan/{scan_id}/results"
        print(f"\n请求URL: {url}")
        
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                
                print(f"\n✅ API响应成功")
                print(f"状态: {data.get('status')}")
                print(f"目标: {data.get('target')}")
                print(f"开放端口数: {len(data.get('open_ports', []))}")
                print(f"服务数: {len(data.get('services', []))}")
                print(f"漏洞数: {len(data.get('vulnerabilities', []))}")
                print(f"总漏洞数: {data.get('total_vulnerabilities')}")
                
                # 打印漏洞详情
                vulns = data.get('vulnerabilities', [])
                if vulns:
                    print(f"\n发现 {len(vulns)} 个CVE:")
                    for i, vuln in enumerate(vulns[:10], 1):  # 只显示前10个
                        print(f"\n{i}. {vuln.get('cve_id')}")
                        print(f"   严重程度: {vuln.get('severity')}")
                        print(f"   CVSS评分: {vuln.get('cvss_score')}")
                        print(f"   描述: {vuln.get('description', '')[:80]}...")
                        print(f"   有exploit: {vuln.get('exploits_available')}")
                        print(f"   受影响版本: {vuln.get('affected_versions')}")
                else:
                    print("\n❌ 漏洞列表为空！")
                    print(f"完整响应: {data}")
            else:
                print(f"\n❌ API请求失败: {response.status}")
                text = await response.text()
                print(f"响应: {text}")

if __name__ == "__main__":
    asyncio.run(test_api())
