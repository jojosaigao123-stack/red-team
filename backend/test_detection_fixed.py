"""
测试修复后的检测功能
"""
from vuln_rules_improved import ImprovedVulnRuleEngine

# 创建引擎
engine = ImprovedVulnRuleEngine()

# 测试数据 - 模拟 testphp.vulnweb.com 的页面
test_cases = [
    {
        'name': '带cat参数的URL',
        'url': 'http://testphp.vulnweb.com/listproducts.php?cat=1',
        'html': '<html><body>Products</body></html>',
        'headers': {'server': 'nginx/1.19.0', 'x-powered-by': 'PHP/5.6.40'},
        'forms': []
    },
    {
        'name': '带artist参数的URL',
        'url': 'http://testphp.vulnweb.com/artists.php?artist=1',
        'html': '<html><body>Artists</body></html>',
        'headers': {'server': 'nginx/1.19.0'},
        'forms': []
    },
    {
        'name': '搜索表单',
        'url': 'http://testphp.vulnweb.com/',
        'html': '<html><body>Home</body></html>',
        'headers': {'server': 'nginx/1.19.0'},
        'forms': [
            {
                'action': 'search.php?test=query',
                'method': 'POST',
                'inputs': [
                    {'name': 'searchFor', 'type': 'text'},
                    {'name': 'goButton', 'type': 'submit'}
                ]
            }
        ]
    },
    {
        'name': '搜索页面带参数',
        'url': 'http://testphp.vulnweb.com/search.php?searchFor=test',
        'html': '<html><body>Search results</body></html>',
        'headers': {},
        'forms': []
    }
]

print("=" * 80)
print("测试修复后的漏洞检测")
print("=" * 80)

for i, test in enumerate(test_cases, 1):
    print(f"\n测试 {i}: {test['name']}")
    print(f"URL: {test['url']}")
    print(f"表单数: {len(test['forms'])}")
    
    results = engine.analyze(
        url=test['url'],
        html=test['html'],
        headers=test['headers'],
        forms=test['forms'],
        inputs=[]
    )
    
    print(f"检测到 {len(results)} 个漏洞:")
    for vuln in results:
        print(f"  [{vuln.severity.upper()}] {vuln.type}: {vuln.description}")
        if vuln.payload:
            print(f"    Payload: {vuln.payload[:80]}")
        if vuln.test_url:
            print(f"    Test URL: {vuln.test_url[:80]}")

print("\n" + "=" * 80)
print("测试完成")
print("=" * 80)
