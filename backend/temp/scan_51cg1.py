#!/usr/bin/env python3
"""
主动扫描 51cg1.com 并记录真实漏洞
用于优化检测程序
"""

import requests
import re
from urllib.parse import urlparse, urljoin

def scan_target(url):
    """扫描目标网站"""
    print(f"\n{'='*80}")
    print(f"🎯 主动扫描: {url}")
    print(f"{'='*80}\n")
    
    results = {
        'url': url,
        'tech_stack': {},
        'vulnerabilities': [],
        'false_positives': [],
        'recommendations': []
    }
    
    try:
        # 1. 获取响应头
        print("📡 步骤1: 获取响应头...")
        response = requests.get(url, timeout=10, allow_redirects=True)
        headers = response.headers
        
        print(f"状态码: {response.status_code}")
        print(f"最终URL: {response.url}")
        print("\n响应头:")
        for key, value in headers.items():
            print(f"  {key}: {value}")
        
        # 2. 分析技术栈
        print(f"\n{'='*80}")
        print("🔍 步骤2: 分析技术栈...")
        print(f"{'='*80}")
        
        # Server
        server = headers.get('Server', 'Unknown')
        results['tech_stack']['server'] = server
        print(f"✅ Server: {server}")
        
        # X-Powered-By
        powered_by = headers.get('X-Powered-By', 'None')
        results['tech_stack']['powered_by'] = powered_by
        print(f"✅ X-Powered-By: {powered_by}")
        
        # Content-Type
        content_type = headers.get('Content-Type', 'Unknown')
        results['tech_stack']['content_type'] = content_type
        print(f"✅ Content-Type: {content_type}")
        
        # 3. 检测CMS/框架
        print(f"\n{'='*80}")
        print("🔍 步骤3: 检测CMS/框架...")
        print(f"{'='*80}")
        
        html = response.text
        
        # WordPress
        if 'wp-content' in html or 'wp-includes' in html:
            results['tech_stack']['cms'] = 'WordPress'
            print("✅ 检测到: WordPress")
            
            # 检测WordPress版本
            version_match = re.search(r'wp-includes/js/.*?ver=([0-9.]+)', html)
            if version_match:
                wp_version = version_match.group(1)
                results['tech_stack']['wordpress_version'] = wp_version
                print(f"   版本: {wp_version}")
        
        # Struts2
        if '.action' in html or '.do' in html:
            # 检查是否真的是Struts2应用
            if 'struts' in server.lower() or 'struts' in powered_by.lower():
                results['tech_stack']['framework'] = 'Struts2'
                print("✅ 检测到: Struts2 (真实应用)")
            else:
                print("⚠️  HTML中包含.action/.do，但不是Struts2应用（可能是文章内容）")
                results['false_positives'].append({
                    'type': 'Struts2',
                    'reason': 'HTML内容包含关键词，但响应头无Struts2特征'
                })
        
        # 用友NC
        if '用友' in html or 'yonyou' in html.lower():
            # 检查是否真的是用友NC
            if '/servlet/~ic/' in html or 'yonyou' in server.lower():
                results['tech_stack']['framework'] = '用友NC'
                print("✅ 检测到: 用友NC (真实应用)")
            else:
                print("⚠️  HTML中包含'用友'，但不是用友NC应用（可能是文章内容）")
                results['false_positives'].append({
                    'type': '用友NC',
                    'reason': 'HTML内容包含关键词，但无用友NC特征'
                })
        
        # 4. 检测真实漏洞
        print(f"\n{'='*80}")
        print("🔍 步骤4: 检测真实漏洞...")
        print(f"{'='*80}")
        
        # 安全响应头
        security_headers = {
            'X-Frame-Options': 'medium',
            'Content-Security-Policy': 'low',
            'X-Content-Type-Options': 'low',
            'Strict-Transport-Security': 'medium' if url.startswith('https') else None,
        }
        
        for header, severity in security_headers.items():
            if severity and header not in headers:
                vuln = {
                    'type': 'header',
                    'severity': severity,
                    'description': f'缺少 {header} 响应头',
                    'confirmed': True
                }
                results['vulnerabilities'].append(vuln)
                print(f"❌ 漏洞: 缺少 {header} 响应头 [{severity}]")
        
        # PHP版本检测
        if 'PHP' in powered_by:
            php_version_match = re.search(r'PHP/([0-9.]+)', powered_by)
            if php_version_match:
                php_version = php_version_match.group(1)
                results['tech_stack']['php_version'] = php_version
                print(f"✅ PHP版本: {php_version}")
                
                # 检查PHP版本漏洞
                major_minor = '.'.join(php_version.split('.')[:2])
                if float(major_minor) < 8.3:
                    vuln = {
                        'type': 'cve',
                        'cve_id': 'CVE-2024-2756',
                        'severity': 'high',
                        'description': f'PHP {php_version} < 8.3.0 存在Cookie绕过漏洞',
                        'confirmed': True
                    }
                    results['vulnerabilities'].append(vuln)
                    print(f"❌ CVE: CVE-2024-2756 - PHP Cookie绕过 [high]")
        
        # 5. 生成建议
        print(f"\n{'='*80}")
        print("💡 步骤5: 生成优化建议...")
        print(f"{'='*80}")
        
        if results['false_positives']:
            results['recommendations'].append({
                'type': 'detection_logic',
                'priority': 'high',
                'description': '检测逻辑需要改进：不应检查HTML内容，只检查响应头和URL路径'
            })
            print("📌 建议: 改进检测逻辑，避免HTML内容导致误报")
        
        if results['tech_stack'].get('cms') == 'WordPress':
            results['recommendations'].append({
                'type': 'wordpress_scan',
                'priority': 'medium',
                'description': '检测到WordPress，应该扫描插件和主题漏洞'
            })
            print("📌 建议: 添加WordPress插件/主题漏洞扫描")
        
        # 6. 总结
        print(f"\n{'='*80}")
        print("📊 扫描总结")
        print(f"{'='*80}")
        print(f"✅ 真实漏洞: {len(results['vulnerabilities'])} 个")
        print(f"⚠️  误报项: {len(results['false_positives'])} 个")
        print(f"💡 优化建议: {len(results['recommendations'])} 条")
        
        return results
        
    except Exception as e:
        print(f"❌ 扫描失败: {e}")
        return None

if __name__ == '__main__':
    # 扫描目标
    target = 'https://51cg1.com'
    results = scan_target(target)
    
    if results:
        # 保存结果
        import json
        with open('scan_51cg1_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n✅ 结果已保存到: scan_51cg1_results.json")
