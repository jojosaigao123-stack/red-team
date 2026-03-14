"""
简单测试漏洞检测规则
"""

from vuln_rules_improved import ImprovedVulnRuleEngine

# 模拟一个简单的页面
url = "http://testphp.vulnweb.com/listproducts.php?cat=1"
html = """
<html>
<head><title>Test PHP</title></head>
<body>
<form method="POST" action="/login.php">
    <input type="text" name="username">
    <input type="password" name="password">
    <input type="submit" value="Login">
</form>
<a href="/product.php?id=1">Product 1</a>
<a href="/search.php?q=test">Search</a>
</body>
</html>
"""

headers = {
    'Server': 'nginx/1.10.0',
    'X-Powered-By': 'PHP/5.6.40',
    'Content-Type': 'text/html',
}

forms = [
    {
        'action': '/login.php',
        'method': 'POST',
        'inputs': [
            {'name': 'username', 'type': 'text'},
            {'name': 'password', 'type': 'password'},
            {'name': 'submit', 'type': 'submit'},
        ]
    }
]

print("="*60)
print("测试漏洞检测规则")
print("="*60)
print(f"\nURL: {url}")
print(f"HTML 长度: {len(html)}")
print(f"响应头: {headers}")
print(f"表单数: {len(forms)}")

# 测试检测
engine = ImprovedVulnRuleEngine()
vulns = engine.analyze(
    url=url,
    html=html,
    headers=headers,
    forms=forms,
    inputs=[],
    tech_stack={}
)

print(f"\n检测到 {len(vulns)} 个漏洞:\n")

if len(vulns) == 0:
    print("❌ 没有检测到任何漏洞！这不对！")
    print("\n应该检测到:")
    print("1. 缺少 X-Frame-Options 响应头")
    print("2. Server 头泄露版本")
    print("3. X-Powered-By 泄露")
    print("4. URL 参数 cat 可能存在 SQL 注入")
    print("5. URL 参数 id 可能存在 SQL 注入")
    print("6. 登录表单缺少 CSRF Token")
else:
    for i, vuln in enumerate(vulns, 1):
        print(f"{i}. [{vuln.severity.upper()}] {vuln.type}")
        print(f"   位置: {vuln.location}")
        print(f"   描述: {vuln.description}")
        if vuln.payload:
            print(f"   Payload: {vuln.payload[:50]}")
        print()

print("="*60)
