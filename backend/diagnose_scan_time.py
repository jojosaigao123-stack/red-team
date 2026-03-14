#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断扫描时间 - 分析各个阶段的耗时
"""

import asyncio
import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


async def test_port_scan_time():
    """测试端口扫描时间"""
    from host_scanner.port_scanner import get_port_scanner
    from host_scanner.models import ScanMode
    
    print("\n" + "="*70)
    print("测试端口扫描时间")
    print("="*70)
    
    target = "127.0.0.1"  # 本地测试
    
    scanner = get_port_scanner()
    
    # 测试不同模式
    modes = [
        (ScanMode.QUICK, "快速扫描 (TOP 100)"),
        (ScanMode.STANDARD, "标准扫描 (TOP 1000)"),
        (ScanMode.HTB, "HTB模式 (1-10000)")
    ]
    
    for mode, desc in modes:
        print(f"\n{desc}:")
        start = time.time()
        
        try:
            results = await scanner.scan_by_mode(target, mode)
            elapsed = time.time() - start
            
            print(f"  耗时: {elapsed:.2f}秒")
            print(f"  发现: {len(results)}个开放端口")
        except Exception as e:
            elapsed = time.time() - start
            print(f"  耗时: {elapsed:.2f}秒")
            print(f"  错误: {e}")


async def test_directory_brute_time():
    """测试目录爆破时间"""
    import aiohttp
    
    print("\n" + "="*70)
    print("测试目录爆破时间")
    print("="*70)
    
    target = "http://example.com"
    
    # 模拟200个目录
    directories = [f"/test{i}" for i in range(200)]
    
    print(f"\n目标: {target}")
    print(f"目录数: {len(directories)}")
    
    # 测试串行
    print(f"\n串行模式:")
    start = time.time()
    
    async with aiohttp.ClientSession() as session:
        found = 0
        for directory in directories[:10]:  # 只测试10个
            url = target + directory
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=2), ssl=False) as response:
                    if response.status < 400:
                        found += 1
            except:
                pass
    
    elapsed = time.time() - start
    estimated_full = elapsed * 20  # 估算200个的时间
    
    print(f"  10个目录耗时: {elapsed:.2f}秒")
    print(f"  估算200个: {estimated_full:.2f}秒")
    
    # 测试并发
    print(f"\n并发模式 (50个并发):")
    start = time.time()
    
    async def check_directory(session, directory):
        url = target + directory
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=2), ssl=False) as response:
                return response.status < 400
        except:
            return False
    
    async with aiohttp.ClientSession() as session:
        semaphore = asyncio.Semaphore(50)
        
        async def check_with_semaphore(directory):
            async with semaphore:
                return await check_directory(session, directory)
        
        results = await asyncio.gather(*[check_with_semaphore(d) for d in directories[:10]])
        found = sum(results)
    
    elapsed = time.time() - start
    estimated_full = elapsed * 20  # 估算200个的时间
    
    print(f"  10个目录耗时: {elapsed:.2f}秒")
    print(f"  估算200个: {estimated_full:.2f}秒")


async def analyze_scan_phases():
    """分析扫描各阶段的理论时间"""
    print("\n" + "="*70)
    print("扫描阶段时间分析")
    print("="*70)
    
    phases = [
        ("主机发现", "1-2秒", "ping检测"),
        ("端口扫描 (HTB)", "120-180秒", "10000端口，200线程"),
        ("服务检测", "5-10秒", "检测开放端口的服务"),
        ("操作系统检测", "2-5秒", "基于TTL和服务特征"),
        ("CVE扫描", "10-30秒", "查询CVE数据库"),
        ("Web扫描", "5-10秒", "检测Web服务"),
        ("子域名枚举", "30-60秒", "如果启用"),
        ("目录爆破 (旧)", "1000秒", "200个目录，串行"),
        ("目录爆破 (新)", "20秒", "200个目录，50并发"),
        ("弱密码测试", "30-60秒", "如果启用"),
        ("漏洞利用", "10-30秒", "如果启用"),
    ]
    
    print("\n各阶段预计时间:")
    total_min = 0
    total_max = 0
    
    for phase, time_range, desc in phases:
        print(f"\n{phase}:")
        print(f"  时间: {time_range}")
        print(f"  说明: {desc}")
        
        # 解析时间范围
        if "-" in time_range:
            min_time, max_time = time_range.replace("秒", "").split("-")
            total_min += int(min_time)
            total_max += int(max_time)
    
    print(f"\n" + "="*70)
    print(f"总计（所有功能启用）:")
    print(f"  最快: {total_min}秒 ({total_min/60:.1f}分钟)")
    print(f"  最慢: {total_max}秒 ({total_max/60:.1f}分钟)")
    
    print(f"\n" + "="*70)
    print(f"常见配置:")
    print(f"\n1. 基础扫描（端口+服务）:")
    print(f"   时间: 125-190秒 (2-3分钟)")
    
    print(f"\n2. 完整扫描（不含目录爆破）:")
    print(f"   时间: 150-250秒 (2.5-4分钟)")
    
    print(f"\n3. 完整扫描（含目录爆破-旧版）:")
    print(f"   时间: 1150-1250秒 (19-21分钟) ❌ 太慢")
    
    print(f"\n4. 完整扫描（含目录爆破-新版）:")
    print(f"   时间: 170-270秒 (3-4.5分钟) ✅ 优化后")


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("扫描时间诊断工具")
    print("="*70)
    
    # 分析理论时间
    await analyze_scan_phases()
    
    # 测试端口扫描
    # await test_port_scan_time()
    
    # 测试目录爆破
    # await test_directory_brute_time()
    
    print("\n" + "="*70)
    print("诊断建议")
    print("="*70)
    
    print("\n如果扫描时间过长，检查以下几点:")
    print("\n1. 端口扫描 (最耗时)")
    print("   • HTB模式扫描10000端口需要2-3分钟")
    print("   • 如果更慢，检查网络延迟")
    print("   • 建议: 使用快速模式（TOP 100）")
    
    print("\n2. 目录爆破 (已优化)")
    print("   • 旧版: 200个目录需要17分钟 ❌")
    print("   • 新版: 200个目录只需20秒 ✅")
    print("   • 如果仍然慢，检查是否使用了旧代码")
    
    print("\n3. CVE扫描")
    print("   • 每个服务需要2-5秒")
    print("   • 如果服务很多，会比较慢")
    print("   • 建议: 可以禁用CVE扫描")
    
    print("\n4. 其他功能")
    print("   • 子域名枚举: 30-60秒")
    print("   • 弱密码测试: 30-60秒")
    print("   • 漏洞利用: 10-30秒")
    print("   • 建议: 按需启用")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
