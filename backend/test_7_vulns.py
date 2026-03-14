#!/usr/bin/env python3
"""测试7种漏洞检测是否正常工作"""
from vuln_rules_improved import ImprovedVulnRuleEngine

# 创建引擎
engine = ImprovedVulnRuleEngine()

# 测试数据
test_url = "http://testphp.vulnweb.com/search.php?test=hello&file=test.txt"
test_html = """
<html>
<body>
<form method="POST" action="/login">
    <input type="text" name="username">
    <input type="password" name="password">
    <input type="submit">
</form>
<form method="POST" action="/upload">
    <input type="file" name="upload">
    <input type="submit">
</form>
<script>
document.write(location.href);
</script>
</body>
</html>
"""
test_headers = {
    'Server': 'nginx/1.19.0',
    'X-Powered-By': 'PHP/5.6.40'
}
test_forms = [
    {
        'action': '/login',
        'method': 'POST',
        'inputs': [
            {'name': 'username', 'type': 'text'},
            {'name': 'password', 'type': 'password'},
        ]
    },
    {
        'action': '/upload',
        'method': 'POST',
        'inputs': [
            {'name': 'upload', 'type': 'file'},
        ]
    }
]

print("测试7种漏洞检测...\n")
print("="*80)

# 运行检测
vulns = engine.analyze(test_url, test_html, test_headers, test_forms, [])

# 统计漏洞类型
vuln_types = {}
for vuln in vulns:
    vuln_type = vuln.type
    if vuln_type not in vuln_types:
        vuln_types[vuln_type] = []
    vuln_types[vuln_type].append(vuln)

print(f"\n检测到 {len(vulns)} 个漏洞，{len(vuln_types)} 种类型:\n")

# 显示每种类型
for vuln_type, items in sorted(vuln_types.items()):
    print(f"[{vuln_type.upper()}] - {len(items)} 个")
    for vuln in items[:2]:  # 只显示前2个
        print(f"  - [{vuln.severity}] {vuln.description[:60]}")

print("\n" + "="*80)
print("\n期望的7种漏洞类型检测:")
expected = {
    'sqli': 'SQL注入',
    'xss': 'XSS跨站脚本', 
    'path_traversal': '路径遍历',
    'csrf': 'CSRF跨站请求伪造',
    'xxe': 'XXE外部实体注入',
    'file_upload': '文件上传',
    'info_disclosure': '信息泄露'
}

for exp_type, desc in expected.items():
    found = exp_type in vuln_types
    status = "✅" if found else "❌"
    count = len(vuln_types.get(exp_type, [])) if found else 0
    print(f"  {status} {exp_type} ({desc}): {count} 个")

print("\n" + "="*80)
print("\n结论:")
detected_count = sum(1 for exp_type in expected.keys() if exp_type in vuln_types)
if detected_count == 7:
    print("✅ 所有7种漏洞检测都正常工作！")
elif detected_count >= 5:
    print(f"⚠️  检测到 {detected_count}/7 种漏洞类型，部分功能正常")
else:
    print(f"❌ 只检测到 {detected_count}/7 种漏洞类型，需要检查代码")
