"""
测试 testphp.vulnweb.com 的漏洞检测
"""

from vuln_rules_improved import ImprovedVulnRuleEngine

# 创建检测引擎
engine = ImprovedVulnRuleEngine()

# 测试 testphp.vulnweb.com 的常见URL
test_urls = [
    "http://testphp.vulnweb.com/artists.php?artist=1",
    "http://testphp.vulnweb.com/listproducts.php?cat=1",
    "http://testphp.vulnweb.com/search.php?test=query",
    "http://testphp.vulnweb.com/showimage.php?file=./pictures/1.jpg",
]

print("=" * 80)
print("测试 testphp.vulnweb.com 漏洞检测")
print("=" * 80)

for url in test_urls:
    print(f"\n测试 URL: {url}")
    print("-" * 80)
    
    # 模拟页面数据
    html = "<html><body>Test page</body></html>"
    headers = {
        "Server": "nginx/1.4.1",
        "Content-Type": "text/html"
    }
    forms = []
    inputs = []
    
    # 执行检测
    results = engine.analyze(url, html, headers, forms, inputs)
    
    if results:
        print(f"✅ 检测到 {len(results)} 个漏洞:")
        for vuln in results:
            print(f"  - [{vuln.severity.upper()}] {vuln.type}: {vuln.description}")
            print(f"    位置: {vuln.location}")
            if vuln.test_url:
                print(f"    测试URL: {vuln.test_url}")
    else:
        print("❌ 未检测到漏洞")

print("\n" + "=" * 80)
print("检测完成")
print("=" * 80)
