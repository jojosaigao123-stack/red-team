#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断Web扫描问题
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner
from host_scanner.config import TOP_1000_PORTS


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("诊断Web扫描问题")
    print("="*70)
    
    target = "10.129.100.169"
    
    print(f"\n目标: {target}")
    print(f"配置的扫描范围: {TOP_1000_PORTS}")
    
    scanner = get_port_scanner()
    
    # 测试1: 快速扫描几个端口
    print(f"\n{'='*70}")
    print("测试1: 快速扫描几个端口 (21, 22, 80)")
    print(f"{'='*70}\n")
    
    try:
        results = await asyncio.wait_for(
            scanner.scan_ports(target, "21,22,80", 'connect', timeout=60),
            timeout=120
        )
        print(f"✅ 结果: {len(results)} 个开放端口")
        for port_obj in results:
            print(f"  • {port_obj.port} - {port_obj.service}")
    except asyncio.TimeoutError:
        print("❌ 超时!")
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    # 测试2: 使用scan_by_mode (HTB模式)
    print(f"\n{'='*70}")
    print("测试2: 使用scan_by_mode (HTB模式)")
    print(f"{'='*70}\n")
    
    from host_scanner.models import ScanMode
    
    try:
        results = await asyncio.wait_for(
            scanner.scan_by_mode(target, ScanMode.HTB),
            timeout=120
        )
        print(f"✅ 结果: {len(results)} 个开放端口")
        for port_obj in results:
            print(f"  • {port_obj.port} - {port_obj.service}")
    except asyncio.TimeoutError:
        print("❌ 超时!")
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
