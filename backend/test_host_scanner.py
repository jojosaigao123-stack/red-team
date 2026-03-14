# -*- coding: utf-8 -*-
"""
测试主机扫描器
"""

import asyncio
import sys
from host_scanner import (
    get_orchestrator,
    ScanConfig,
    ScanMode
)


async def test_scan(target: str):
    """测试扫描功能"""
    print(f"开始扫描目标: {target}")
    print("=" * 60)
    
    # 创建扫描配置
    config = ScanConfig(
        scan_mode=ScanMode.QUICK,  # 快速扫描模式
        enable_service_detection=True,
        enable_os_detection=True,
        enable_cve_scan=False,  # 暂时禁用CVE扫描
        enable_web_scan=False,
        enable_subdomain_enum=False,
        enable_directory_brute=False,
        enable_credential_test=False,
        enable_exploit=False
    )
    
    # 获取编排器
    orchestrator = get_orchestrator()
    
    # 注册事件回调
    def on_event(event):
        print(f"[事件] {event.type}: {event.data}")
    
    # 启动扫描
    scan_id = await orchestrator.scan_host(target, config)
    orchestrator.register_event_callback(scan_id, on_event)
    
    print(f"扫描ID: {scan_id}")
    print("扫描进行中...")
    print()
    
    # 等待扫描完成
    while True:
        await asyncio.sleep(2)
        
        # 获取扫描进度
        progress = await orchestrator.get_scan_progress(scan_id)
        if progress:
            print(f"进度: {progress.progress:.1f}% - {progress.phase.value}")
        
        # 获取扫描结果
        result = await orchestrator.get_scan_result(scan_id)
        if result and result.status.value in ['completed', 'failed', 'stopped']:
            break
    
    # 显示结果
    print()
    print("=" * 60)
    print("扫描完成!")
    print("=" * 60)
    
    if result:
        print(f"状态: {result.status.value}")
        print(f"目标: {result.target}")
        print(f"主机状态: {result.host_status}")
        print(f"扫描时长: {result.duration:.2f}秒")
        print()
        
        print(f"开放端口 ({len(result.open_ports)}):")
        for port in result.open_ports:
            print(f"  - {port.port}/{port.protocol} ({port.service or 'unknown'})")
        print()
        
        if result.services:
            print(f"服务信息 ({len(result.services)}):")
            for service in result.services:
                print(f"  - {service.port}: {service.service_name} {service.version}")
        print()
        
        if result.os_info:
            print(f"操作系统:")
            print(f"  - 家族: {result.os_info.os_family}")
            print(f"  - 名称: {result.os_info.os_name}")
            print(f"  - 置信度: {result.os_info.confidence}%")
        print()
        
        if result.errors:
            print(f"错误 ({len(result.errors)}):")
            for error in result.errors:
                print(f"  - {error}")
        
        if result.warnings:
            print(f"警告 ({len(result.warnings)}):")
            for warning in result.warnings:
                print(f"  - {warning}")


async def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python test_host_scanner.py <目标IP>")
        print("示例: python test_host_scanner.py 10.129.95.90")
        sys.exit(1)
    
    target = sys.argv[1]
    
    try:
        await test_scan(target)
    except KeyboardInterrupt:
        print("\n扫描被用户中断")
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
