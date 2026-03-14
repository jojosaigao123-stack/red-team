"""
测试PHP漏洞检测
"""

from vuln_rules_improved import ImprovedVulnRuleEngine

# 模拟testphp.vulnweb.com的响应
url = "http://testphp.vulnweb.com/artists.php"
html = "<html><body>Test</body></html>"
headers = {
    'Server': 'nginx/1.19.0',
    'X-Powered-By': 'PHP/5.6.40-38+ubuntu20.04.1+deb.sury.org+1',
    'Content-Type': 'text/html; charset=UTF-8'
}

print("=" * 60)
print("测试PHP漏洞检测")
print("=" * 60)
print(f"URL: {url}")
print(f"Server: {headers['Server']}")
print(f"X-Powered-By: {headers['X-Powered-By']}")
print("=" * 60)

# 创建检测引擎
engine = ImprovedVulnRuleEngine()

# 执行检测
vulns = engine._check_cve_accurate(url, html, headers)

print("\n" + "=" * 60)
print("检测结果")
print("=" * 60)

# 过滤PHP相关的CVE
php_vulns = [v for v in vulns if 'php' in v.description.lower() or 'php' in v.cve_id.lower()]

if php_vulns:
    print(f"✅ 检测到 {len(php_vulns)} 个PHP漏洞:")
    for vuln in php_vulns:
        print(f"  - {vuln.cve_id}: {vuln.description}")
        print(f"    严重性: {vuln.severity}")
        print(f"    检测方式: {vuln.payload}")
else:
    print("❌ 没有检测到PHP漏洞")

print("\n所有CVE检测结果:")
for vuln in vulns:
    print(f"  - {vuln.cve_id}: {vuln.description}")
