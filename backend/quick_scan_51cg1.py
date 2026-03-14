"""
快速扫描 51cg1.com - 针对静态博客优化
"""

import requests
import urllib3
from urllib.parse import urljoin

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

target = "http://51cg1.com"
session = requests.Session()
session.verify = False

print(f"🎯 快速扫描: {target}")
print("=" * 80)

# 1. 基本信息
print("\n[信息收集]")
r = session.get(target, timeout=5)
print(f"✓ 状态: {r.status_code}")
print(f"✓ Server: {r.headers.get('Server', 'Unknown')}")
print(f"✓ 页面大小: {len(r.text)} bytes")

# 检测CMS
if 'wp-content' in r.text or 'wp-includes' in r.text:
    print("✓ CMS: WordPress")
elif 'typecho' in r.text.lower():
    print("✓ CMS: Typecho")
elif '/usr/themes/' in r.text:
    print("✓ CMS: Typecho (确认)")

# 2. 敏感文件扫描
print("\n[敏感文件扫描]")
sensitive_files = [
    # WordPress
    '/wp-admin/',
    '/wp-login.php',
    '/wp-config.php',
    '/xmlrpc.php',
    '/readme.html',
    
    # Typecho
    '/admin/',
    '/admin/login.php',
    '/config.inc.php',
    '/install.php',
    '/install/',
    
    # 通用
    '/.git/config',
    '/.git/HEAD',
    '/.env',
    '/.DS_Store',
    '/phpinfo.php',
    '/info.php',
    '/test.php',
    '/phpmyadmin/',
    '/adminer.php',
    '/backup.sql',
    '/database.sql',
    '/dump.sql',
    '/.htaccess',
    '/web.config',
    
    # 备份文件
    '/backup/',
    '/backups/',
    '/bak/',
    '/old/',
    '/temp/',
    '/tmp/',
]

found_files = []
for path in sensitive_files:
    test_url = urljoin(target, path)
    try:
        r = session.get(test_url, timeout=3, allow_redirects=False)
        if r.status_code in [200, 301, 302]:
            found_files.append((test_url, r.status_code, len(r.text)))
            print(f"🔥 发现: {test_url} (状态: {r.status_code}, 大小: {len(r.text)})")
    except:
        pass

# 3. 目录扫描
print("\n[目录扫描]")
directories = [
    '/admin/',
    '/administrator/',
    '/backend/',
    '/manage/',
    '/panel/',
    '/upload/',
    '/uploads/',
    '/files/',
    '/images/',
    '/static/',
    '/assets/',
    '/api/',
    '/backup/',
]

found_dirs = []
for dir_path in directories:
    test_url = urljoin(target, dir_path)
    try:
        r = session.get(test_url, timeout=3, allow_redirects=False)
        if r.status_code in [200, 301, 403]:
            found_dirs.append((test_url, r.status_code))
            print(f"✓ 目录: {test_url} (状态: {r.status_code})")
    except:
        pass

# 4. 安全头检测
print("\n[安全响应头]")
r = session.get(target, timeout=5)
headers = r.headers

security_headers = [
    'X-Frame-Options',
    'X-Content-Type-Options',
    'X-XSS-Protection',
    'Content-Security-Policy',
    'Strict-Transport-Security',
]

missing_headers = []
for header in security_headers:
    if header not in headers:
        missing_headers.append(header)
        print(f"✗ 缺少: {header}")
    else:
        print(f"✓ 存在: {header} = {headers[header]}")

# 5. 尝试常见漏洞路径
print("\n[漏洞探测]")
vuln_paths = [
    # WordPress漏洞
    '/wp-json/wp/v2/users',  # 用户枚举
    '/wp-json/wp/v2/posts',  # 文章枚举
    
    # Typecho漏洞
    '/install.php',  # 安装页面
    '/admin/login.php',  # 后台登录
]

for path in vuln_paths:
    test_url = urljoin(target, path)
    try:
        r = session.get(test_url, timeout=3)
        if r.status_code == 200 and len(r.text) > 100:
            print(f"🔥 可访问: {test_url}")
    except:
        pass

# 6. 生成报告
print("\n" + "=" * 80)
print("📊 扫描报告")
print("=" * 80)

print(f"\n目标: {target}")
print(f"Server: {session.get(target).headers.get('Server', 'Unknown')}")

if found_files:
    print(f"\n🔥 发现敏感文件 ({len(found_files)}个):")
    for url, status, size in found_files:
        print(f"  • {url} (状态: {status}, 大小: {size} bytes)")

if found_dirs:
    print(f"\n✓ 发现目录 ({len(found_dirs)}个):")
    for url, status in found_dirs:
        print(f"  • {url} (状态: {status})")

if missing_headers:
    print(f"\n⚠️  缺少安全响应头 ({len(missing_headers)}个):")
    for header in missing_headers:
        print(f"  • {header}")

print("\n💡 建议:")
print("  1. 这是一个静态博客网站，主要风险在于:")
print("     - 后台登录页面暴露")
print("     - 敏感文件泄露")
print("     - 缺少安全响应头")
print("  2. 需要手工测试:")
print("     - 后台登录弱密码")
print("     - 文件上传功能")
print("     - 评论功能XSS")

print("\n" + "=" * 80)
