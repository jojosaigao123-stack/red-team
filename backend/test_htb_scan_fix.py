#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试HTB扫描修复 - 验证端口扫描和主机存活检测
"""

import asyncio
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

async def test_host_alive():
    """测试主机存活检测"""
    from host_scanner.utils import check_host_alive
    
    print("=" * 80)
    print("测试1: 主机存活检测")
    print("=" * 80)
    print()
    
    target = "10.129.98.72"
    print(f"[*] 检测目标: {target}")
    
    is_alive = await check_host_alive(target, timeout=3)
    
    if is_alive:
        print(f"[+] ✅ 主机在线")
    else:
        print(f"[-] ❌ 主机离线")
    
    print()
    return is_alive

async def test_port_scan():
    """测试端口扫描"""
    from host_scanner.port_scanner import get_port_scanner
    
    print("=" * 80)
    print("测试2: 端口扫描（Python fallback）")
    print("=" * 80)
    print()
    
    target = "10.129.98.72"
    ports = "21,22,23,25,53,80,443,445,3389,8080"
    
    print(f"[*] 目标: {target}")
    print(f"[*] 端口: {ports}")
    print()
    
    scanner = get_port_scanner()
    
    try:
        # 强制使用Python扫描（测试fallback）
        print("[*] 使用Python原生扫描...")
        open_ports = await scanner._scan_with_python(target, ports, timeout=30)
        
        print()
        print("=" * 80)
        print("扫描结果")
        print("=" * 80)
        print()
        
        if open_ports:
            print(f"✅ 发现 {len(open_ports)} 个开放端口:\n")
            for port in open_ports:
                print(f"  端口 {port.port:5d}  -  {port.service}  ({port.state})")
        else:
            print("❌ 没有发现开放端口")
        
        print()
        return open_ports
        
    except Exception as e:
        print(f"[-] 扫描失败: {e}")
        import traceback
        traceback.print_exc()
        return []

async def test_full_scan():
    """测试完整扫描流程"""
    from host_scanner.orchestrator import get_orchestrator
    from host_scanner.models import ScanConfig, ScanMode
    
    print("=" * 80)
    print("测试3: 完整扫描流程")
    print("=" * 80)
    print()
    
    target = "10.129.98.72"
    
    config = ScanConfig(
        scan_mode=ScanMode.QUICK,
        enable_service_detection=True,
        enable_os_detection=False,
        enable_cve_scan=False,
        enable_web_scan=False,
        enable_subdomain_enum=False,
        enable_directory_brute=False,
        enable_credential_test=False,
        enable_exploit=False
    )
    
    print(f"[*] 目标: {target}")
    print(f"[*] 模式: QUICK")
    print()
    
    orchestrator = get_orchestrator()
    
    try:
        print("[*] 开始扫描...")
        scan_id = await orchestrator.scan_host(target, config)
        print(f"[+] 扫描ID: {scan_id}")
        print()
        
        # 等待扫描完成
        print("[*] 等待扫描完成...")
        for i in range(60):
            await asyncio.sleep(1)
            result = await orchestrator.get_scan_result(scan_id)
            
            if result.status.value in ['completed', 'failed', 'stopped']:
                break
            
            print(f"  进度: {i+1}/60秒", end='\r')
        
        print()
        print()
        
        # 获取结果
        result = await orchestrator.get_scan_result(scan_id)
        
        print("=" * 80)
        print("扫描结果")
        print("=" * 80)
        print()
        print(f"状态: {result.status.value}")
        print(f"主机状态: {result.host_status}")
        print(f"开放端口: {len(result.open_ports)}")
        print(f"服务: {len(result.services)}")
        print(f"CVE: {len(result.cves)}")
        print()
        
        if result.open_ports:
            print("开放端口列表:")
            for port in result.open_ports:
                print(f"  {port.port:5d}  -  {port.service}")
            print()
        
        if result.errors:
            print("错误:")
            for error in result.errors:
                print(f"  - {error}")
            print()
        
        return result
        
    except Exception as e:
        print(f"[-] 扫描失败: {e}")
        import traceback
        traceback.print_exc()
        return None

async def main():
    print()
    print("🔍 HTB扫描修复验证")
    print()
    
    # 测试1: 主机存活
    is_alive = await test_host_alive()
    
    if not is_alive:
        print("⚠️  主机检测失败，但会继续扫描（已修复）")
        print()
    
    # 测试2: 端口扫描
    open_ports = await test_port_scan()
    
    if not open_ports:
        print("⚠️  端口扫描未发现开放端口")
        print()
    
    # 测试3: 完整流程
    # result = await test_full_scan()
    
    print("=" * 80)
    print("测试完成")
    print("=" * 80)
    print()
    
    if open_ports:
        print("✅ 修复成功！发现开放端口")
        print()
        print("下一步:")
        print("  1. 重启后端服务: Ctrl+C 然后 python backend/main.py")
        print("  2. Web页面重新扫描")
        print("  3. 连接Telnet: python backend/connect_telnet.py")
    else:
        print("❌ 未发现开放端口")
        print()
        print("可能原因:")
        print("  1. VPN未连接")
        print("  2. 目标IP错误")
        print("  3. 防火墙阻止")
        print()
        print("建议:")
        print("  1. 检查VPN: ping 10.129.98.72")
        print("  2. 检查HTB靶机状态")
    
    print()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[*] 用户中断")
    except Exception as e:
        print(f"\n[-] 错误: {e}")
        import traceback
        traceback.print_exc()
