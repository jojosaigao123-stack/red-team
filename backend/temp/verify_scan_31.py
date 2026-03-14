#!/usr/bin/env python3
"""
验证扫描#31的漏洞payload
"""

import sqlite3
import requests
import time

def get_vulnerabilities(scan_id=31):
    """从数据库获取漏洞"""
    conn = sqlite3.connect('scanner.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, type, severity, location, description, payload
        FROM vulnerabilities 
        WHERE scan_id = ?
        ORDER BY 
            CASE severity
                WHEN 'critical' THEN 1
                WHEN 'high' THEN 2
                WHEN 'medium' THEN 3
                WHEN 'low' THEN 4
                ELSE 5
            END,
            type
    ''', (scan_id,))
    
    vulns = []
    for row in cursor.fetchall():
        vulns.append({
            'id': row[0],
            'type': row[1],
            'severity': row[2],
            'location': row[3],
            'description': row[4],
            'payload': row[5]
        })
    
    conn.close()
    return vulns

def verify_vulnerability(vuln):
    """验证单个漏洞"""
    try:
        test_data = {
            "url": vuln['location'],
            "vuln_type": vuln['type'],
            "severity": vuln['severity'],
            "payload": vuln['payload'] or '',
            "cve_id": ''
        }
        
        # 从描述中提取CVE ID
        if 'CVE-' in vuln['description']:
            import re
            match = re.search(r'CVE-\d{4}-\d+', vuln['description'])
            if match:
                test_data['cve_id'] = match.group(0)
        
        response = requests.post(
            'http://localhost:8000/api/test/vulnerability',
            json=test_data,
            timeout=10
        )
        result = response.json()
        
        return result
        
    except Exception as e:
        return {'error': str(e)}

def main():
    print(f"\n{'='*80}")
    print(f"🔬 验证扫描#31的漏洞Payload")
    print(f"{'='*80}\n")
    
    # 获取漏洞
    vulns = get_vulnerabilities(31)
    print(f"总漏洞数: {len(vulns)}\n")
    
    # 按类型统计
    by_type = {}
    for vuln in vulns:
        vuln_type = vuln['type']
        if vuln_type not in by_type:
            by_type[vuln_type] = []
        by_type[vuln_type].append(vuln)
    
    print("漏洞类型统计:")
    for vuln_type, items in sorted(by_type.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  {vuln_type}: {len(items)} 个")
    
    # 只验证中危及以上的漏洞
    high_risk_vulns = [v for v in vulns if v['severity'] in ['critical', 'high', 'medium']]
    print(f"\n需要验证的中危及以上漏洞: {len(high_risk_vulns)} 个\n")
    
    # 验证前10个
    verified_count = 0
    failed_count = 0
    
    for i, vuln in enumerate(high_risk_vulns[:10], 1):
        print(f"\n[{i}/10] 验证漏洞:")
        print(f"  ID: {vuln['id']}")
        print(f"  类型: {vuln['type']}")
        print(f"  严重性: {vuln['severity']}")
        print(f"  位置: {vuln['location'][:80]}...")
        print(f"  描述: {vuln['description']}")
        print(f"  Payload: {vuln['payload'][:100] if vuln['payload'] else 'None'}...")
        
        result = verify_vulnerability(vuln)
        
        if result.get('error'):
            print(f"  ⚠️  验证出错: {result['error']}")
            failed_count += 1
        elif result.get('vulnerable'):
            print(f"  ✅ 验证成功！漏洞确认")
            print(f"     状态码: {result.get('status_code')}")
            if result.get('evidence'):
                print(f"     证据: {result.get('evidence')[:100]}...")
            verified_count += 1
        else:
            print(f"  ❌ 验证失败: {result.get('message', '未检测到漏洞特征')}")
            failed_count += 1
        
        time.sleep(1)
    
    # 总结
    print(f"\n{'='*80}")
    print(f"📊 验证总结")
    print(f"{'='*80}")
    print(f"总漏洞数: {len(vulns)}")
    print(f"中危及以上: {len(high_risk_vulns)}")
    print(f"已验证: 10")
    print(f"  成功: {verified_count}")
    print(f"  失败: {failed_count}")
    print(f"  成功率: {verified_count/10*100:.1f}%")

if __name__ == '__main__':
    main()
