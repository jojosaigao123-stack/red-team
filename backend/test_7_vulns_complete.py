#!/usr/bin/env python3
"""完整测试7种漏洞检测"""
from vuln_rules_improved import ImprovedVulnRuleEngine

engine = ImprovedVulnRuleEngine()

print("="*80)
print("完整测试 - 7种漏洞检测")
print("="*80)

# 测试1: XXE检测
print("\n[测试1] XXE检测 - URL包含'xml'")
url1 = "http://example.com/api/xml"
html1 = "<html></html>"
vulns1 = engine.analyze(url1, html1, {}, [], [])
xxe_found = any(v.type == 'xxe' for v in vulns1)
print(f"  结果: {'✅ 检测到XXE' if xxe_found else '❌ 未检测到XXE'}")

# 测试2: Info Disclosure检测
print("\n[测试2] Info Disclosure检测 - HTML包含敏感信息")
url2 = "http://example.com/test"
html2 = """
<html>
<body>
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
</body>
</html>
"""
vulns2 = engine.analyze(url2, html2, {}, [], [])
info_found = any(v.type == 'info_disclosure' for v in vulns2)
print(f"  结果: {'✅ 检测到Info Disclosure' if info_found else '❌ 未检测到Info Disclosure'}")

# 测试3: 完整测试 - 包含所有漏洞类型的场景
print("\n[测试3] 完整场景测试")
url3 = "http://testphp.vulnweb.com/api/search.php?test=hello&file=test.txt&id=1"
html3 = """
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
<form method="POST" action="/api/data">
    <input type="text" name="xml_data">
    <input type="submit">
</form>
<script>
document.write(location.href);
</script>
<pre>
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
</pre>
</body>
</html>
"""
headers3 = {
    'Server': 'nginx/1.19.0',
    'X-Powered-By': 'PHP/5.6.40'
}
forms3 = [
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
    },
    {
        'action': '/api/data',
        'method': 'POST',
        'inputs': [
            {'name': 'xml_data', 'type': 'text'},
        ]
    }
]

vulns3 = engine.analyze(url3, html3, headers3, forms3, [])

# 统计
vuln_types = {}
for vuln in vulns3:
    vuln_type = vuln.type
    if vuln_type not in vuln_types:
        vuln_types[vuln_type] = []
    vuln_types[vuln_type].append(vuln)

print(f"\n  检测到 {len(vulns3)} 个漏洞，{len(vuln_types)} 种类型")

# 检查7种类型
expected = {
    'sqli': 'SQL注入',
    'xss': 'XSS跨站脚本', 
    'path_traversal': '路径遍历',
    'csrf': 'CSRF跨站请求伪造',
    'xxe': 'XXE外部实体注入',
    'file_upload': '文件上传',
    'info_disclosure': '信息泄露'
}

print("\n" + "="*80)
print("7种漏洞类型检测结果:")
print("="*80)

detected_count = 0
for exp_type, desc in expected.items():
    found = exp_type in vuln_types
    status = "✅" if found else "❌"
    count = len(vuln_types.get(exp_type, [])) if found else 0
    print(f"  {status} {exp_type:20s} ({desc:20s}): {count} 个")
    if found:
        detected_count += 1

print("\n" + "="*80)
print(f"总结: 检测到 {detected_count}/7 种漏洞类型")
print("="*80)

if detected_count == 7:
    print("\n✅✅✅ 所有7种漏洞检测都正常工作！")
    print("\n现在你可以重新扫描 testphp.vulnweb.com 来看到完整结果！")
else:
    print(f"\n⚠️ 只检测到 {detected_count}/7 种，缺少:")
    for exp_type, desc in expected.items():
        if exp_type not in vuln_types:
            print(f"  - {exp_type} ({desc})")
