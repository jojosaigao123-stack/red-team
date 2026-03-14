#!/usr/bin/env python3
"""
完整扫描 51cg1.com 并验证payload
使用完整的扫描器，包括CVE检测
"""

import requests
import json
import time

def trigger_scan(target_url):
    """触发扫描"""
    print(f"\n{'='*80}")
    print(f"🎯 触发完整扫描: {target_url}")
    print(f"{'='*80}\n")
    
    # 启动扫描
    scan_params = {
        "target": target_url,
        "maxDepth": 2,
        "maxPages": 50,
        "concurrency": 5,
        "enableXSS": True,
        "enableSQLi": True,
        "enablePathTraversal": True,
        "enableCSRF": True,
        "enableSSRF": True,
        "enableCVE": True,
        "enableHeaders": True,
        "enablePorts": False,
        "enableSensitive": True,
        "useVision": False,
        "crawlSpeed": "fast",
        "maxActionsPerPage": 5
    }
    
    try:
        response = requests.post(
            'http://localhost:8000/api/scan/start',
            json=scan_params,
            timeout=10
        )
        result = response.json()
        
        if result.get('success'):
            scan_id = result.get('scan_id')
            print(f"✅ 扫描已启动，ID: {scan_id}")
            return scan_id
        else:
            print(f"❌ 启动失败: {result.get('detail', result.get('error'))}")
            return None
            
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def wait_for_scan(scan_id, max_wait=300):
    """等待扫描完成"""
    print(f"\n⏳ 等待扫描完成（最多{max_wait}秒）...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait:
        try:
            response = requests.get(f'http://localhost:8000/api/scan/{scan_id}')
            scan_info = response.json()
            
            status = scan_info.get('status')
            pages_scanned = scan_info.get('pages_scanned', 0)
            vulns_found = scan_info.get('vulnerabilities_found', 0)
            
            print(f"  状态: {status}, 页面: {pages_scanned}, 漏洞: {vulns_found}")
            
            if status == 'completed':
                print(f"\n✅ 扫描完成！")
                return True
            elif status == 'failed':
                print(f"\n❌ 扫描失败")
                return False
            
            time.sleep(5)
            
        except Exception as e:
            print(f"  查询失败: {e}")
            time.sleep(5)
    
    print(f"\n⏰ 超时")
    return False

def get_vulnerabilities(scan_id):
    """获取漏洞列表"""
    print(f"\n{'='*80}")
    print(f"📊 获取漏洞列表")
    print(f"{'='*80}\n")
    
    try:
        response = requests.get(f'http://localhost:8000/api/scan/{scan_id}/vulnerabilities')
        vulns = response.json()
        
        print(f"发现 {len(vulns)} 个漏洞\n")
        
        # 按类型分组
        by_type = {}
        for vuln in vulns:
            vuln_type = vuln.get('type', 'unknown')
            if vuln_type not in by_type:
                by_type[vuln_type] = []
            by_type[vuln_type].append(vuln)
        
        # 显示统计
        print("漏洞类型统计:")
        for vuln_type, items in sorted(by_type.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"  {vuln_type}: {len(items)} 个")
        
        return vulns
        
    except Exception as e:
        print(f"❌ 获取失败: {e}")
        return []

def verify_vulnerabilities(vulns):
    """验证漏洞payload"""
    print(f"\n{'='*80}")
    print(f"🔬 验证漏洞Payload")
    print(f"{'='*80}\n")
    
    # 只验证中危及以上的漏洞
    high_risk_vulns = [v for v in vulns if v.get('severity') in ['critical', 'high', 'medium']]
    
    print(f"需要验证的漏洞: {len(high_risk_vulns)} 个\n")
    
    verified_results = []
    
    for i, vuln in enumerate(high_risk_vulns[:10], 1):  # 只验证前10个
        vuln_type = vuln.get('type')
        severity = vuln.get('severity')
        location = vuln.get('location', '')[:80]
        description = vuln.get('description', '')
        
        print(f"\n[{i}/{min(10, len(high_risk_vulns))}] 验证漏洞:")
        print(f"  类型: {vuln_type}")
        print(f"  严重性: {severity}")
        print(f"  位置: {location}...")
        print(f"  描述: {description}")
        
        # 尝试验证
        try:
            # 使用快速测试API
            test_data = {
                "url": location,
                "vuln_type": vuln_type,
                "severity": severity,
                "payload": vuln.get('payload', ''),
                "cve_id": vuln.get('cve_id', '')
            }
            
            response = requests.post(
                'http://localhost:8000/api/test/vulnerability',
                json=test_data,
                timeout=10
            )
            result = response.json()
            
            if result.get('vulnerable'):
                print(f"  ✅ 验证成功！漏洞确认")
                print(f"     状态码: {result.get('status_code')}")
                if result.get('evidence'):
                    print(f"     证据: {result.get('evidence')[:100]}...")
                verified_results.append({
                    'vuln': vuln,
                    'verified': True,
                    'result': result
                })
            else:
                print(f"  ❌ 验证失败: {result.get('message', '未检测到漏洞特征')}")
                verified_results.append({
                    'vuln': vuln,
                    'verified': False,
                    'result': result
                })
                
        except Exception as e:
            print(f"  ⚠️  验证出错: {e}")
            verified_results.append({
                'vuln': vuln,
                'verified': False,
                'error': str(e)
            })
        
        time.sleep(1)  # 避免请求过快
    
    return verified_results

def generate_report(scan_id, vulns, verified_results):
    """生成报告"""
    print(f"\n{'='*80}")
    print(f"📝 生成报告")
    print(f"{'='*80}\n")
    
    report = {
        'scan_id': scan_id,
        'total_vulnerabilities': len(vulns),
        'by_type': {},
        'by_severity': {},
        'verified_count': sum(1 for r in verified_results if r.get('verified')),
        'verified_results': verified_results
    }
    
    # 按类型统计
    for vuln in vulns:
        vuln_type = vuln.get('type', 'unknown')
        report['by_type'][vuln_type] = report['by_type'].get(vuln_type, 0) + 1
    
    # 按严重性统计
    for vuln in vulns:
        severity = vuln.get('severity', 'unknown')
        report['by_severity'][severity] = report['by_severity'].get(severity, 0) + 1
    
    # 保存报告
    with open('temp/full_scan_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 报告已保存到: temp/full_scan_report.json")
    
    # 显示摘要
    print(f"\n{'='*80}")
    print(f"📊 扫描摘要")
    print(f"{'='*80}")
    print(f"总漏洞数: {report['total_vulnerabilities']}")
    print(f"\n按类型:")
    for vuln_type, count in sorted(report['by_type'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {vuln_type}: {count}")
    print(f"\n按严重性:")
    for severity, count in sorted(report['by_severity'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {severity}: {count}")
    print(f"\n验证结果:")
    print(f"  已验证: {report['verified_count']}/{len(verified_results)}")
    print(f"  成功率: {report['verified_count']/len(verified_results)*100:.1f}%" if verified_results else "  N/A")
    
    return report

if __name__ == '__main__':
    target = 'https://51cg1.com'
    
    # 1. 触发扫描
    scan_id = trigger_scan(target)
    if not scan_id:
        print("❌ 无法启动扫描")
        exit(1)
    
    # 2. 等待完成
    if not wait_for_scan(scan_id, max_wait=300):
        print("❌ 扫描未完成")
        exit(1)
    
    # 3. 获取漏洞
    vulns = get_vulnerabilities(scan_id)
    if not vulns:
        print("⚠️  未发现漏洞")
        exit(0)
    
    # 4. 验证payload
    verified_results = verify_vulnerabilities(vulns)
    
    # 5. 生成报告
    report = generate_report(scan_id, vulns, verified_results)
    
    print(f"\n✅ 完整扫描和验证完成！")
