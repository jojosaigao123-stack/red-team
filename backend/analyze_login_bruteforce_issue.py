#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析登录爆破为什么没有执行
"""

import sqlite3
import json

def analyze():
    print("=" * 80)
    print("登录爆破问题分析")
    print("=" * 80)
    
    conn = sqlite3.connect('backend/scanner.db')
    cursor = conn.cursor()
    
    # 1. 检查pages表结构
    cursor.execute("PRAGMA table_info(pages)")
    columns = [row[1] for row in cursor.fetchall()]
    print(f"\npages表字段: {columns}")
    
    # 2. 查看最近扫描的页面数据
    cursor.execute("SELECT * FROM pages WHERE scan_id = 46 LIMIT 1")
    page = cursor.fetchone()
    
    if page:
        print(f"\n找到页面数据，字段数: {len(page)}")
        print(f"字段值:")
        for i, col in enumerate(columns):
            value = page[i]
            if isinstance(value, str) and len(value) > 100:
                print(f"  {col}: {value[:100]}...")
            else:
                print(f"  {col}: {value}")
    else:
        print("\n❌ 没有找到页面数据")
    
    # 3. 检查配置
    cursor.execute("SELECT config FROM scans WHERE id = 46")
    config_json = cursor.fetchone()[0]
    config = json.loads(config_json)
    
    print(f"\n扫描配置:")
    print(f"  enableLoginBruteforce: {config.get('enableLoginBruteforce', '未设置')}")
    print(f"  bruteforceMaxAttempts: {config.get('bruteforceMaxAttempts', '未设置')}")
    print(f"  bruteforceDelay: {config.get('bruteforceDelay', '未设置')}")
    
    # 4. 分析问题
    print("\n" + "=" * 80)
    print("问题分析:")
    print("=" * 80)
    
    print("\n1. 检查登录爆破是否启用:")
    if 'enableLoginBruteforce' not in config:
        print("   ❌ 配置中没有 enableLoginBruteforce 字段")
        print("   ✅ 解决方案: 默认应该启用，代码中有 .get('enableLoginBruteforce', True)")
    elif config.get('enableLoginBruteforce') == False:
        print("   ❌ enableLoginBruteforce 被设置为 False")
        print("   ✅ 解决方案: 需要在前端启用登录爆破选项")
    else:
        print("   ✅ enableLoginBruteforce 已启用")
    
    print("\n2. 检查是否检测到表单:")
    # 这里需要检查爬取的数据中是否有表单
    # 由于数据结构可能不同，我们需要查看实际的数据
    
    print("\n3. 可能的原因:")
    print("   a) 页面数据中没有 forms 字段")
    print("   b) forms 字段为空数组")
    print("   c) 表单没有被识别为登录表单")
    print("   d) 登录爆破模块导入失败")
    print("   e) 代码逻辑问题")
    
    print("\n4. 建议:")
    print("   - 检查 scanner.py 中的 page.forms 是否有数据")
    print("   - 检查 login_bruteforce.py 是否能正常导入")
    print("   - 添加更多调试日志")
    print("   - 确保 enableLoginBruteforce 默认为 True")
    
    conn.close()
    
    print("\n" + "=" * 80)


if __name__ == '__main__':
    analyze()
