"""
测试漏洞规则引擎
"""
import sys
sys.path.insert(0, '.')

from vuln_rules import VulnRuleEngine

def test_rule_engine():
    engine = VulnRuleEngine()
    
    # 测试用例 1: 安全头检测
    print("=" * 60)
    print("测试 1: 安全响应头检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/",
        html="<html><body>Hello</body></html>",
        headers={},  # 空响应头，应该检测到缺失的安全头
        forms=[],
        inputs=[]
    )
    
    header_vulns = [v for v in vulns if v.type == 'header']
    print(f"发现 {len(header_vulns)} 个安全头问题:")
    for v in header_vulns[:3]:
        print(f"  - [{v.severity}] {v.description}")
    
    # 测试用例 2: SQL 注入检测
    print("\n" + "=" * 60)
    print("测试 2: SQL 注入检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/user?id=1&name=test",
        html="<html><body>User Profile</body></html>",
        headers={},
        forms=[],
        inputs=[]
    )
    
    sqli_vulns = [v for v in vulns if v.type == 'sqli']
    print(f"发现 {len(sqli_vulns)} 个 SQL 注入风险:")
    for v in sqli_vulns:
        print(f"  - [{v.severity}] {v.description}")
        if v.test_url:
            print(f"    测试 URL: {v.test_url}")
    
    # 测试用例 3: XSS 检测
    print("\n" + "=" * 60)
    print("测试 3: XSS 检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/search?q=test&keyword=hello",
        html="<html><body>Search results</body></html>",
        headers={},
        forms=[],
        inputs=[]
    )
    
    xss_vulns = [v for v in vulns if v.type == 'xss']
    print(f"发现 {len(xss_vulns)} 个 XSS 风险:")
    for v in xss_vulns:
        print(f"  - [{v.severity}] {v.description}")
        if v.test_url:
            print(f"    测试 URL: {v.test_url}")
    
    # 测试用例 4: 表单 CSRF 检测
    print("\n" + "=" * 60)
    print("测试 4: CSRF 检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/login",
        html="<html><body>Login</body></html>",
        headers={},
        forms=[{
            'action': '/login',
            'method': 'POST',
            'inputs': [
                {'name': 'username', 'type': 'text'},
                {'name': 'password', 'type': 'password'},
                {'name': 'submit', 'type': 'submit'}
            ]
        }],
        inputs=[]
    )
    
    csrf_vulns = [v for v in vulns if v.type == 'csrf']
    print(f"发现 {len(csrf_vulns)} 个 CSRF 风险:")
    for v in csrf_vulns:
        print(f"  - [{v.severity}] {v.description}")
    
    # 测试用例 5: 信息泄露检测
    print("\n" + "=" * 60)
    print("测试 5: 信息泄露检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/",
        html="""
        <html>
        <body>
        <!-- TODO: remove this password: admin123 -->
        <script>
        var apiKey = "sk-1234567890abcdef1234567890abcdef";
        var dbUrl = "mysql://root:password@localhost:3306/mydb";
        </script>
        </body>
        </html>
        """,
        headers={
            'Server': 'Apache/2.4.41 (Ubuntu)',
            'X-Powered-By': 'PHP/7.4.3'
        },
        forms=[],
        inputs=[]
    )
    
    sensitive_vulns = [v for v in vulns if v.type == 'sensitive_data']
    print(f"发现 {len(sensitive_vulns)} 个信息泄露:")
    for v in sensitive_vulns:
        print(f"  - [{v.severity}] {v.description}")
    
    # 测试用例 6: CVE 检测
    print("\n" + "=" * 60)
    print("测试 6: CVE/框架检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/",
        html="""
        <html>
        <head>
        <script src="/wp-content/themes/theme/js/app.js"></script>
        </head>
        <body>
        Powered by WordPress
        </body>
        </html>
        """,
        headers={
            'Set-Cookie': 'rememberMe=deleteMe; Path=/'
        },
        forms=[],
        inputs=[]
    )
    
    cve_vulns = [v for v in vulns if v.type == 'cve']
    print(f"发现 {len(cve_vulns)} 个 CVE/框架风险:")
    for v in cve_vulns:
        print(f"  - [{v.severity}] {v.description} ({v.cve_id})")
    
    # 测试用例 7: 路径遍历检测
    print("\n" + "=" * 60)
    print("测试 7: 路径遍历检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/download?file=report.pdf&path=/docs",
        html="<html><body>Download</body></html>",
        headers={},
        forms=[],
        inputs=[]
    )
    
    path_vulns = [v for v in vulns if v.type in ['path_traversal', 'lfi']]
    print(f"发现 {len(path_vulns)} 个路径遍历风险:")
    for v in path_vulns:
        print(f"  - [{v.severity}] {v.description}")
        if v.test_url:
            print(f"    测试 URL: {v.test_url}")
    
    # 测试用例 8: 敏感路径检测
    print("\n" + "=" * 60)
    print("测试 8: 敏感路径检测")
    print("=" * 60)
    
    vulns = engine.analyze(
        url="http://example.com/.git/config",
        html="<html><body>Git config</body></html>",
        headers={},
        forms=[],
        inputs=[]
    )
    
    path_vulns = [v for v in vulns if 'Git' in v.description or '.git' in v.description]
    print(f"发现 {len(path_vulns)} 个敏感路径:")
    for v in path_vulns:
        print(f"  - [{v.severity}] {v.description}")
    
    # 汇总
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
    print("规则引擎包含以下检测模块:")
    print("  1. 安全响应头检测 (7 个必需头)")
    print("  2. 信息泄露检测 (密码、API Key、数据库连接等)")
    print("  3. 注入点检测 (SQLi, XSS, 命令注入, SSRF)")
    print("  4. CSRF 检测")
    print("  5. 路径遍历/LFI 检测")
    print("  6. 文件上传检测")
    print("  7. CVE/已知漏洞检测 (143+ CVE, 50+ 技术栈)")
    print("  8. 敏感路径检测 (50+ 路径)")
    print("  9. Cookie 安全检测")
    print("  10. DOM XSS 检测")


if __name__ == '__main__':
    test_rule_engine()
