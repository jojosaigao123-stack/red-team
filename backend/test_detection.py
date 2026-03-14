"""
测试漏洞检测规则
"""

import asyncio
import aiohttp
from vuln_rules_improved import ImprovedVulnRuleEngine

async def test_detection():
    url = "http://testphp.vulnweb.com/"
    
    # 获取页面
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            html = await response.text()
            headers = dict(response.headers)
    
    print(f"URL: {url}")
    print(f"HTML 长度: {len(html)}")
    print(f"响应头: {list(headers.keys())}")
    print("\n" + "="*60)
    
    # 测试检测
    engine = ImprovedVulnRuleEngine()
    vulns = engine.analyze(
        url=url,
        html=html,
        headers=headers,
        forms=[],
        inputs=[],
        tech_stack={}
    )
    
    print(f"\n检测到 {len(vulns)} 个漏洞:\n")
    
    for i, vuln in enumerate(vulns, 1):
        print(f"{i}. [{vuln.severity.upper()}] {vuln.type}")
        print(f"   位置: {vuln.location}")
        print(f"   描述: {vuln.description}")
        if vuln.payload:
            print(f"   Payload: {vuln.payload}")
        if vuln.remediation:
            print(f"   修复: {vuln.remediation}")
        print()

if __name__ == '__main__':
    asyncio.run(test_detection())
