#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Web API扫描功能
模拟前端调用后端API
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner import get_orchestrator, ScanConfig, ScanMode


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("测试Web API扫描功能")
    print("="*70)
    
    target = "10.129.100.169"
    
    print(f"\n目标: {target}")
    print(f"模式: HTB")
    print(f"配置: 端口扫描 + 服务检测")
    
    # 构建扫描配置（模拟Web界面）
    config = ScanConfig(
        scan_mode=ScanMode.HTB,
        enable_service_detection=True,
        enable_os_detection=False,
        enable_cve_scan=False,
        enable_web_scan=False,
        enable_subdomain_enum=False,
        enable_directory_brute=False,
        enable_credential_test=False,
        enable_exploit=False
    )
    
    # 获取编排器
    orchestrator = get_orchestrator()
    
    print(f"\n{'='*70}")
    print("启动扫描...")
    print(f"{'='*70}\n")
    
    # 启动扫描
    scan_id = await orchestrator.scan_host(target, config)
    print(f"✅ 扫描已启动: {scan_id}")
    
    # 等待扫描完成
    print(f"\n等待扫描完成...")
    
    # 轮询扫描状态
    import time
    start_time = time.time()
    last_progress = -1
    
    while True:
        await asyncio.sleep(2)
        
        # 获取进度
        progress = await orchestrator.get_scan_progress(scan_id)
        if progress:
            if progress.progress != last_progress:
                elapsed = time.time() - start_time
                print(f"  [{elapsed:.0f}s] {progress.phase.value}: {progress.progress}% - {progress.current_task}")
                last_progress = progress.progress
        
        # 获取结果
        result = await orchestrator.get_scan_result(scan_id)
        if result and result.status.value in ['completed', 'failed', 'stopped']:
            break
        
        # 超时保护
        if time.time() - start_time > 300:  # 5分钟超时
            print("\n⚠️  扫描超时（5分钟）")
            break
    
    # 获取最终结果
    result = await orchestrator.get_scan_result(scan_id)
    
    print(f"\n{'='*70}")
    print("扫描结果")
    print(f"{'='*70}\n")
    
    if result:
        print(f"状态: {result.status.value}")
        print(f"耗时: {result.duration:.2f}秒" if result.duration else "N/A")
        print(f"主机状态: {result.host_status}")
        
        if result.open_ports:
            print(f"\n✅ 发现 {len(result.open_ports)} 个开放端口:")
            for port in sorted(result.open_ports, key=lambda x: x.port):
                print(f"  • {port.port:5d}/{port.protocol:3s} - {port.service}")
        else:
            print(f"\n❌ 未发现开放端口")
        
        if result.services:
            print(f"\n✅ 检测到 {len(result.services)} 个服务:")
            for service in result.services:
                version_info = f" {service.version}" if service.version else ""
                print(f"  • {service.port:5d} - {service.service_name}{version_info}")
        
        if result.errors:
            print(f"\n❌ 错误:")
            for error in result.errors:
                print(f"  • {error}")
        
        if result.warnings:
            print(f"\n⚠️  警告:")
            for warning in result.warnings:
                print(f"  • {warning}")
    else:
        print("❌ 无法获取扫描结果")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
