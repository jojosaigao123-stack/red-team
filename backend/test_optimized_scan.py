#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试优化后的扫描 - Semaphore控制并发
"""

import asyncio
import sys
import os
import time
import psutil

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner
from host_scanner.models import ScanMode


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("测试优化后的扫描 - Semaphore控制并发")
    print("="*70)
    
    target = "10.129.100.169"
    
    print(f"\n目标: {target}")
    print(f"扫描范围: 1-10000端口")
    print(f"并发控制: Semaphore(500) - 最多500个并发连接")
    print(f"单端口超时: 连接2秒 + Banner 1秒 + HTTP 1秒 = 最多4秒")
    
    # 获取初始CPU和内存
    process = psutil.Process()
    initial_cpu = process.cpu_percent()
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    print(f"\n初始状态:")
    print(f"  CPU: {initial_cpu:.1f}%")
    print(f"  内存: {initial_memory:.1f} MB")
    
    scanner = get_port_scanner()
    
    print(f"\n{'='*70}")
    print("开始扫描...")
    print(f"{'='*70}\n")
    
    start_time = time.time()
    
    # 使用HTB模式扫描
    results = await scanner.scan_by_mode(target, ScanMode.HTB)
    
    elapsed = time.time() - start_time
    
    # 获取扫描后CPU和内存
    final_cpu = process.cpu_percent()
    final_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    # 结果
    print(f"\n{'='*70}")
    print("扫描结果")
    print(f"{'='*70}\n")
    
    print(f"⏱️  扫描耗时: {elapsed:.2f}秒 ({elapsed/60:.1f}分钟)")
    print(f"\n资源使用:")
    print(f"  CPU峰值: {final_cpu:.1f}%")
    print(f"  内存峰值: {final_memory:.1f} MB (增加 {final_memory - initial_memory:.1f} MB)")
    
    if results:
        print(f"\n✅ 发现 {len(results)} 个开放端口:\n")
        for port_obj in sorted(results, key=lambda x: x.port):
            print(f"  • {port_obj.port:5d}/{port_obj.protocol:3s} - {port_obj.service}")
    else:
        print(f"\n❌ 未发现开放端口")
        print(f"  （可能是目标主机离线或所有端口关闭）")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
