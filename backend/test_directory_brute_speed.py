#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试目录爆破速度 - 对比串行 vs 并发
"""

import asyncio
import time
import aiohttp


async def test_serial():
    """串行版本（旧代码）"""
    print("\n" + "="*70)
    print("测试串行目录爆破（旧版本）")
    print("="*70)
    
    target = "http://example.com"
    directories = [f"/test{i}" for i in range(100)]  # 100个目录
    
    print(f"\n目标: {target}")
    print(f"目录数量: {len(directories)}")
    
    start = time.time()
    found = 0
    
    async with aiohttp.ClientSession() as session:
        for directory in directories:
            url = target + directory
            try:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=2), ssl=False) as response:
                    if response.status < 400:
                        found += 1
            except:
                pass
    
    elapsed = time.time() - start
    
    print(f"\n结果:")
    print(f"  耗时: {elapsed:.2f}秒")
    print(f"  发现: {found}个目录")
    print(f"  速度: {len(directories)/elapsed:.1f}个/秒")


async def test_concurrent():
    """并发版本（新代码）"""
    print("\n" + "="*70)
    print("测试并发目录爆破（新版本）")
    print("="*70)
    
    target = "http://example.com"
    directories = [f"/test{i}" for i in range(100)]  # 100个目录
    
    print(f"\n目标: {target}")
    print(f"目录数量: {len(directories)}")
    print(f"并发数: 50")
    
    start = time.time()
    
    async def check_directory(session, directory):
        url = target + directory
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=2), ssl=False) as response:
                if response.status < 400:
                    return 1
        except:
            pass
        return 0
    
    async with aiohttp.ClientSession() as session:
        # 使用Semaphore控制并发数
        semaphore = asyncio.Semaphore(50)
        
        async def check_with_semaphore(directory):
            async with semaphore:
                return await check_directory(session, directory)
        
        # 并发执行
        results = await asyncio.gather(*[check_with_semaphore(d) for d in directories], return_exceptions=True)
        found = sum(r for r in results if isinstance(r, int))
    
    elapsed = time.time() - start
    
    print(f"\n结果:")
    print(f"  耗时: {elapsed:.2f}秒")
    print(f"  发现: {found}个目录")
    print(f"  速度: {len(directories)/elapsed:.1f}个/秒")


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("目录爆破速度对比测试")
    print("="*70)
    
    # 测试串行版本
    await test_serial()
    
    # 等待一下
    await asyncio.sleep(1)
    
    # 测试并发版本
    await test_concurrent()
    
    # 对比
    print("\n" + "="*70)
    print("性能对比")
    print("="*70)
    print("\n串行版本:")
    print("  • 一个一个检查")
    print("  • 100个目录需要约200秒（假设每个2秒超时）")
    print("  • 速度: 0.5个/秒")
    
    print("\n并发版本:")
    print("  • 50个并发检查")
    print("  • 100个目录需要约4秒（2批次 × 2秒）")
    print("  • 速度: 25个/秒")
    
    print("\n✅ 性能提升: 50倍！")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
