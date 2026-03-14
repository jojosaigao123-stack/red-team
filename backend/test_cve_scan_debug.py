#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试CVE扫描功能 - 调试版本
"""

import asyncio
import sys
sys.path.insert(0, '.')

from host_scanner import get_orchestrator, ScanConfig, ScanMode

async def test_cve_scan():
    """测试CVE扫描"""
    
    print("=" * 60)
    print("测试CVE扫描功能")
    print("=" * 60)
    print()
    
    # 创建配置
    config = ScanConfig(
        scan_mode=ScanMode.HTB,
        enable_service_detection=True,
        enable_os_detection=True,
        enable_cve_scan=True,  # 启用CVE扫描
        enable_web_scan=False,
        enable_subdomain_enum=False,
        enable_directory_brute=False,
        enable_credential_test=False,
        enable_exploit=False
    )
    
    print(f"配置:")
    print(f"  - 服务检测: {config.enable_service_detection}")
    print(f"  - OS检测: {config.enable_os_detection}")
    print(f"  - CVE扫描: {config.enable_cve_scan}")
    print()
    
    # 获取编排器
    orchestrator = get_orchestrator()
    
    # 启动扫描
    target = "127.0.0.1"
    print(f"开始扫描: {target}")
    print()
    
    scan_id = await orchestrator.scan_host(target, config)
    print(f"扫描ID: {scan_id}")
    print()
    
    # 等待扫描完成
    print("等待扫描完成...")
    while True:
        await asyncio.sleep(2)
        
        progress = await orchestrator.get_scan_progress(scan_id)
        if not progress:
            break
        
        print(f"  阶段: {progress.phase.value}")
        print(f"  进度: {progress.progress}%")
        print(f"  当前任务: {progress.current_task}")
        print(f"  端口: {progress.ports_scanned}")
        print(f"  服务: {progress.services_detected}")
        print(f"  漏洞: {progress.vulnerabilities_found}")
        print()
        
        # 检查是否完成
        result = await orchestrator.get_scan_result(scan_id)
        if result and result.status.value in ['completed', 'failed', 'stopped']:
            break
    
    # 获取最终结果
    result = await orchestrator.get_scan_result(scan_id)
    
    print("=" * 60)
    print("扫描结果")
    print("=" * 60)
    print(f"状态: {result.status.value}")
    print(f"开放端口: {len(result.open_ports)}")
    print(f"检测到的服务: {len(result.services)}")
    print()
    
    if result.services:
        print("服务列表:")
        for service in result.services:
            print(f"  - 端口 {service.port}: {service.service_name} {service.version}")
    else:
        print("⚠️  没有检测到服务！")
        print("   这就是为什么CVE扫描没有执行的原因！")
    print()
    
    print(f"CVE漏洞: {len(result.cves)}")
    if result.cves:
        print("CVE列表:")
        for cve in result.cves:
            print(f"  - {cve.cve_id}: {cve.severity} - {cve.description[:50]}...")
    else:
        print("⚠️  没有发现CVE漏洞")
        if not result.services:
            print("   原因: 没有检测到服务")
        elif not config.enable_cve_scan:
            print("   原因: CVE扫描未启用")
        else:
            print("   原因: 服务没有已知CVE或CVE扫描失败")
    print()
    
    if result.errors:
        print("错误:")
        for error in result.errors:
            print(f"  ❌ {error}")
    
    if result.warnings:
        print("警告:")
        for warning in result.warnings:
            print(f"  ⚠️  {warning}")
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_cve_scan())
