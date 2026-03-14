#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试HTB扫描 - 1-10000端口，优化后的超时
"""

import asyncio
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner
from host_scanner.models import ScanMode


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("测试HTB扫描 - 1-10000端口")
    print("="*70)
    
    target = "10.129.100.169"
    
    print(f"\n目标: {target}")
    print(f"扫描范围: 1-10000端口")
    print(f"超时设置: 连接2秒, Banner 1秒, HTTP 1秒")
    print(f"并发: 1000个端口/批次")
    
    scanner = get_port_scanner()
    
    print(f"\n{'='*70}")
    print("开始扫描...")
    print(f"{'='*70}\n")
    
    start_time = time.time()
    
    # 使用HTB模式扫描
    results = await scanner.scan_by_mode(target, ScanMode.HTB)
    
    elapsed = time.time() - start_time
    
    # 结果
    print(f"\n{'='*70}")
    print("扫描结果")
    print(f"{'='*70}\n")
    
    print(f"⏱️  扫描耗时: {elapsed:.2f}秒 ({elapsed/60:.1f}分钟)")
    
    if results:
        print(f"\n✅ 发现 {len(results)} 个开放端口:\n")
        for port_obj in sorted(results, key=lambda x: x.port):
            print(f"  • {port_obj.port:5d}/{port_obj.protocol:3s} - {port_obj.service}")
    else:
        print(f"\n❌ 未发现开放端口")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
