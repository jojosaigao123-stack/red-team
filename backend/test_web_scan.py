#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Web扫描功能 - 模拟页面扫描
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("测试Web扫描功能（模拟页面扫描）")
    print("="*70)
    
    target = "10.129.100.169"
    
    print(f"\n目标: {target}")
    print(f"扫描范围: 1-10000端口")
    print(f"方法: Python扫描器（TCP Connect + Banner验证）")
    print(f"超时: 连接5秒, Banner 3秒（适应高延迟网络）")
    
    scanner = get_port_scanner()
    
    print(f"\n{'='*70}")
    print("开始扫描...")
    print(f"{'='*70}\n")
    
    # 使用HTB模式扫描（现在是1-10000）
    results = await scanner.scan_ports(target, "1-10000", 'connect', timeout=600)
    
    # 结果
    print(f"\n{'='*70}")
    print("扫描结果")
    print(f"{'='*70}\n")
    
    if results:
        print(f"✅ 发现 {len(results)} 个开放端口:\n")
        for port_obj in sorted(results, key=lambda x: x.port):
            print(f"  • {port_obj.port:5d} - {port_obj.service}")
    else:
        print("❌ 未发现开放端口")
        print("\n可能原因:")
        print("  • 目标主机不在线")
        print("  • 网络不通（VPN断开）")
        print("  • 防火墙阻止连接")
        print("  • 所有端口都未开放")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
