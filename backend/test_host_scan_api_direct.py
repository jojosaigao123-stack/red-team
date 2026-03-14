#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接测试主机扫描API
"""

import asyncio
import json
from host_scanner import get_orchestrator, ScanConfig, ScanMode

async def test_htb_scan():
    """测试HTB扫描"""
    target = "10.129.98.105"
    
    print("="*60)
    print(f"测试主机扫描: {target}")
    print("="*60)
    
    # 创建配置
    config = ScanConfig(
        scan_mode=ScanMode.HTB,
        enable_service_detection=True,
        enable_os_detection=False,
        enable_cve_scan=False,
        enable_web_scan=False
    )
    
    # 获取编排器
    orchestrator = get_orchestrator()
    
    # 启动扫描
    print(f"\n[*] 启动扫描...")
    scan_id = await orchestrator.scan_host(target, config)
    print(f"[+] 扫描ID: {scan_id}")
    
    # 等待扫描完成
    print(f"\n[*] 等待扫描完成...")
    while True:
        progress = await orchestrator.get_scan_progress(scan_id)
        if progress:
            print(f"[*] 阶段: {progress.phase.value}, 进度: {progress.progress}%, 任务: {progress.current_task}")
            print(f"    端口: {progress.ports_scanned}, 服务: {progress.services_detected}, 漏洞: {progress.vulnerabilities_found}")
            
            if progress.progress >= 100:
                break
        
        await asyncio.sleep(2)
    
    # 获取结果
    print(f"\n[*] 获取扫描结果...")
    result = await orchestrator.get_scan_result(scan_id)
    
    if result:
        print(f"\n{'='*60}")
        print("扫描结果")
        print("="*60)
        print(f"目标: {result.target}")
        print(f"状态: {result.status.value}")
        print(f"主机状态: {result.host_status}")
        print(f"耗时: {result.duration}秒")
        print(f"\n开放端口 ({len(result.open_ports)}):")
        for port in result.open_ports:
            print(f"  - {port.port}/{port.protocol} ({port.state}) - {port.service or 'unknown'}")
        
        print(f"\n服务详情 ({len(result.services)}):")
        for service in result.services:
            print(f"  - {service.port}: {service.service_name} {service.version or ''}")
            if service.banner:
                print(f"    Banner: {service.banner[:100]}")
        
        print(f"\n漏洞 ({len(result.cves)}):")
        for cve in result.cves:
            print(f"  - {cve.cve_id} ({cve.severity}) - CVSS: {cve.cvss_score}")
            print(f"    {cve.description[:100]}...")
        
        print(f"\n统计:")
        print(f"  - 扫描端口: {result.total_ports_scanned}")
        print(f"  - 总漏洞: {result.total_vulnerabilities}")
        print(f"  - 严重: {result.critical_vulnerabilities}")
        print(f"  - 高危: {result.high_vulnerabilities}")
        print(f"  - 中危: {result.medium_vulnerabilities}")
        print(f"  - 低危: {result.low_vulnerabilities}")
        print(f"  - 风险评分: {result.risk_score}")
        
        if result.errors:
            print(f"\n错误:")
            for error in result.errors:
                print(f"  - {error}")
        
        if result.warnings:
            print(f"\n警告:")
            for warning in result.warnings:
                print(f"  - {warning}")
        
        # 保存为JSON
        output_file = "htb_scan_result.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'scan_id': result.scan_id,
                'target': result.target,
                'status': result.status.value,
                'host_status': result.host_status,
                'open_ports': [
                    {
                        'port': p.port,
                        'protocol': p.protocol,
                        'state': p.state,
                        'service': p.service
                    }
                    for p in result.open_ports
                ],
                'services': [
                    {
                        'port': s.port,
                        'service_name': s.service_name,
                        'version': s.version,
                        'banner': s.banner
                    }
                    for s in result.services
                ]
            }, f, indent=2, ensure_ascii=False)
        
        print(f"\n[+] 结果已保存到: {output_file}")
    else:
        print("[-] 未找到扫描结果")


if __name__ == "__main__":
    asyncio.run(test_htb_scan())
