#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查扫描日志 - 分析为什么没有登录爆破
"""

import sqlite3
import json
from datetime import datetime

def check_scan_logs():
    """检查扫描日志"""
    print("=" * 80)
    print("扫描日志分析 - 登录爆破检查")
    print("=" * 80)
    
    try:
        conn = sqlite3.connect('backend/scanner.db')
        cursor = conn.cursor()
        
        # 检查表结构
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"\n数据库表: {[t[0] for t in tables]}")
        
        # 检查最近的扫描记录
        cursor.execute("""
            SELECT id, target, status, created_at, result 
            FROM scans 
            ORDER BY id DESC 
            LIMIT 5
        """)
        
        scans = cursor.fetchall()
        
        if not scans:
            print("\n❌ 没有找到扫描记录")
            conn.close()
            return
        
        print(f"\n找到 {len(scans)} 条最近的扫描记录:\n")
        
        for scan in scans:
            scan_id, target, status, created_at, result_json = scan
            
            print("-" * 80)
            print(f"扫描ID: {scan_id}")
            print(f"目标: {target}")
            print(f"状态: {status}")
            print(f"时间: {created_at}")
            
            # 解析结果
            if result_json:
                try:
                    result = json.loads(result_json)
                    
                    # 检查是否有表单
                    pages_crawled = result.get('pages_scanned', 0)
                    vulns_found = result.get('total_vulnerabilities', 0)
                    
                    print(f"爬取页面数: {pages_crawled}")
                    print(f"发现漏洞数: {vulns_found}")
                    
                    # 检查是否有弱密码漏洞
                    has_weak_password = False
                    if 'vulnerabilities' in result:
                        for vuln in result['vulnerabilities']:
                            if vuln.get('type') == 'weak_password':
                                has_weak_password = True
                                print(f"\n✅ 发现弱密码漏洞:")
                                print(f"   位置: {vuln.get('location')}")
                                print(f"   凭据: {vuln.get('payload')}")
                    
                    if not has_weak_password:
                        print("\n❌ 没有发现弱密码漏洞")
                        
                        # 检查是否有表单
                        forms_found = 0
                        login_forms_found = 0
                        
                        # 这里需要检查详细的爬取数据
                        print("\n分析原因:")
                        print("1. 检查是否爬取到登录表单...")
                        
                        # 如果有详细数据，分析
                        if 'pages' in result:
                            for page in result.get('pages', []):
                                page_forms = page.get('forms', [])
                                forms_found += len(page_forms)
                                
                                # 检查是否为登录表单
                                for form in page_forms:
                                    inputs = form.get('inputs', [])
                                    has_password = any(inp.get('type') == 'password' for inp in inputs)
                                    if has_password:
                                        login_forms_found += 1
                                        print(f"\n   ✓ 发现登录表单: {page.get('url')}")
                                        print(f"     表单action: {form.get('action')}")
                                        print(f"     表单method: {form.get('method')}")
                                        print(f"     输入字段: {[inp.get('name') for inp in inputs]}")
                        
                        print(f"\n   总表单数: {forms_found}")
                        print(f"   登录表单数: {login_forms_found}")
                        
                        if login_forms_found == 0:
                            print("\n   ❌ 原因: 没有检测到登录表单")
                            print("   可能原因:")
                            print("   - 页面使用JavaScript动态加载表单")
                            print("   - 表单字段名不常见")
                            print("   - 爬虫没有爬取到登录页面")
                        else:
                            print("\n   ❌ 原因: 检测到登录表单但没有执行爆破")
                            print("   可能原因:")
                            print("   - 登录爆破功能未启用")
                            print("   - 爆破器初始化失败")
                            print("   - 代码逻辑问题")
                    
                except json.JSONDecodeError as e:
                    print(f"结果解析失败: {e}")
            else:
                print("没有结果数据")
        
        conn.close()
        
        print("\n" + "=" * 80)
        print("分析完成")
        print("=" * 80)
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    check_scan_logs()
