#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试端口扫描器修复
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from host_scanner.port_scanner import get_port_scanner
from host_scanner.models import ScanMode


async def test_scanner():
    """测试端口扫描器"""
    target = "10.129.98.72"
    
    print("=" * 80)
    print("测试端口扫描器修复")
    print("=" * 80)
    print()
    print(f"目标: {target}")
    print()
    
    scanner = get_port_scanner()
    
    print("[*] 测试快速扫描（TOP 100端口）...")
    print("[*] 如果nmap失败，会自动fallback到Python扫描")
    print()
    
    try:
        open_ports = await scanner.quick_scan(target)
        
        print()
        print("=" * 80)
        print("扫描结果")
        print("=" * 80)
        print()
        
        if open_ports:
            print(f"✅ 发现 {len(open_ports)} 个开放端口:\n")
            for port in open_ports:
                print(f"  端口 {port.port:5d}  -  {port.service}  ({port.state})")
            print()
            print("修复成功！现在Web页面应该能看到端口了！")
        else:
            print("❌ 没有发现开放端口")
            print("可能的原因:")
            print("  - VPN未连接")
            print("  - 目标IP错误")
            print("  - 防火墙阻止")
        
    except Exception as e:
        print(f"❌ 扫描失败: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    try:
        asyncio.run(test_scanner())
    except KeyboardInterrupt:
        print("\n\n[*] 用户中断")
    except Exception as e:
        print(f"\n[-] 错误: {e}")
        import traceback
        traceback.print_exc()
