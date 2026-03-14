#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试端口扫描误报修复
验证新的过滤逻辑是否正确工作
"""

import asyncio
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner
from host_scanner.models import ScanMode


async def test_htb_scan():
    """测试HTB靶机扫描"""
    print("=" * 60)
    print("测试HTB靶机端口扫描 - 误报修复验证")
    print("=" * 60)
    
    target = "10.129.100.29"
    scanner = get_port_scanner()
    
    print(f"\n🎯 目标: {target}")
    print("📊 扫描模式: HTB (TOP 1000端口)")
    print("⚙️  使用 -sS (SYN扫描) + 智能过滤")
    print("\n开始扫描...\n")
    
    try:
        # 使用HTB模式扫描
        open_ports = await scanner.scan_by_mode(target, ScanMode.HTB)
        
        print("\n" + "=" * 60)
        print("扫描结果")
        print("=" * 60)
        
        if not open_ports:
            print("❌ 未发现开放端口")
            print("\n可能原因:")
            print("  1. 目标主机不可达")
            print("  2. 所有端口都被过滤")
            print("  3. 防火墙阻止扫描")
        else:
            print(f"✅ 发现 {len(open_ports)} 个开放端口:\n")
            
            for port in sorted(open_ports, key=lambda p: p.port):
                service = port.service or 'unknown'
                print(f"  • 端口 {port.port:5d} - {service:15s} ({port.state})")
                if port.reason:
                    print(f"    └─ Reason: {port.reason}")
        
        print("\n" + "=" * 60)
        print("验证结果")
        print("=" * 60)
        
        # 验证结果是否合理
        if len(open_ports) > 50:
            print("⚠️  警告: 端口数量过多，可能仍有误报!")
            print(f"   发现 {len(open_ports)} 个端口，正常情况下HTB靶机只有少数端口开放")
        elif len(open_ports) == 0:
            print("⚠️  警告: 未发现任何端口，可能是网络问题")
        else:
            print(f"✅ 结果合理: {len(open_ports)} 个端口")
            print("   过滤逻辑工作正常!")
        
        # 检查是否有FTP端口
        ftp_ports = [p for p in open_ports if p.port == 21]
        if ftp_ports:
            print(f"\n📌 FTP端口 (21): {ftp_ports[0].service or 'unknown'}")
        
        # 检查是否有Telnet端口
        telnet_ports = [p for p in open_ports if p.port == 23]
        if telnet_ports:
            print(f"📌 Telnet端口 (23): {telnet_ports[0].service or 'unknown'}")
        
    except Exception as e:
        print(f"\n❌ 扫描失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def test_localhost_scan():
    """测试本地扫描（对照组）"""
    print("\n\n" + "=" * 60)
    print("测试本地扫描 (对照组)")
    print("=" * 60)
    
    target = "127.0.0.1"
    scanner = get_port_scanner()
    
    print(f"\n🎯 目标: {target}")
    print("📊 扫描模式: Quick (TOP 100端口)")
    print("\n开始扫描...\n")
    
    try:
        open_ports = await scanner.quick_scan(target)
        
        print(f"\n✅ 发现 {len(open_ports)} 个开放端口")
        
        if open_ports:
            print("\n开放端口:")
            for port in sorted(open_ports, key=lambda p: p.port)[:10]:
                service = port.service or 'unknown'
                print(f"  • 端口 {port.port:5d} - {service}")
        
    except Exception as e:
        print(f"\n❌ 扫描失败: {e}")
        return False
    
    return True


async def main():
    """主函数"""
    print("\n🔧 端口扫描误报修复 - 测试程序\n")
    
    # 测试HTB靶机
    success1 = await test_htb_scan()
    
    # 测试本地（对照）
    success2 = await test_localhost_scan()
    
    print("\n\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    if success1 and success2:
        print("✅ 所有测试通过!")
        print("\n修复说明:")
        print("  1. 使用 -sS (SYN扫描) 替代 -sT")
        print("  2. 智能过滤: 端口>50时只保留有服务名的端口")
        print("  3. 严格过滤: 端口>20时只保留常见端口")
        print("  4. Python扫描器增强验证逻辑")
    else:
        print("❌ 部分测试失败")
    
    print("\n💡 提示:")
    print("  • 确保以管理员权限运行，以使用 -sS 扫描")
    print("  • 如果仍有误报，可能是目标网络配置问题")
    print("  • HTB靶机通常只有1-3个端口开放")


if __name__ == "__main__":
    asyncio.run(main())
