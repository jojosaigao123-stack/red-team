#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对比nmap和Python扫描器
直观展示速度和准确率差异
"""

import asyncio
import subprocess
import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner


async def test_nmap_direct(target: str, ports: str):
    """直接调用nmap测试"""
    print(f"\n{'='*60}")
    print("方法1: nmap直接扫描 (优化参数)")
    print(f"{'='*60}")
    
    cmd = [
        r'D:\nmap\nmap.exe',
        '-sS',
        '-p', ports,
        '-Pn',
        '--open',
        '-T5',
        '--min-rate', '1000',
        '--max-retries', '1',
        '--max-rtt-timeout', '200ms',
        '--initial-rtt-timeout', '100ms',
        target
    ]
    
    print(f"命令: {' '.join(cmd)}")
    print("\n开始扫描...")
    
    start = time.time()
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        elapsed = time.time() - start
        
        # 解析结果
        output = result.stdout
        open_ports = []
        for line in output.split('\n'):
            if '/tcp' in line and 'open' in line:
                parts = line.split()
                if parts:
                    port_str = parts[0].split('/')[0]
                    try:
                        open_ports.append(int(port_str))
                    except:
                        pass
        
        print(f"\n✅ 扫描完成!")
        print(f"⏱️  耗时: {elapsed:.2f} 秒")
        print(f"📊 发现端口: {len(open_ports)} 个")
        
        if open_ports:
            print(f"开放端口: {', '.join(map(str, sorted(open_ports)))}")
        
        # 计算速度
        port_count = int(ports.split('-')[1]) - int(ports.split('-')[0]) + 1
        speed = port_count / elapsed if elapsed > 0 else 0
        print(f"⚡ 扫描速度: {speed:.0f} 端口/秒")
        
        return {
            'method': 'nmap直接',
            'elapsed': elapsed,
            'ports': open_ports,
            'speed': speed
        }
        
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        print(f"\n❌ 扫描超时 ({elapsed:.2f}秒)")
        return None
    except Exception as e:
        elapsed = time.time() - start
        print(f"\n❌ 扫描失败: {e}")
        return None


async def test_python_scanner(target: str, ports: str):
    """使用Python扫描器测试"""
    print(f"\n{'='*60}")
    print("方法2: Python扫描器 (优化后)")
    print(f"{'='*60}")
    
    scanner = get_port_scanner()
    
    print("开始扫描...")
    
    start = time.time()
    
    try:
        # 强制使用Python扫描器
        open_ports = await scanner._scan_with_python(target, ports, 120)
        
        elapsed = time.time() - start
        
        print(f"\n✅ 扫描完成!")
        print(f"⏱️  耗时: {elapsed:.2f} 秒")
        print(f"📊 发现端口: {len(open_ports)} 个")
        
        if open_ports:
            port_nums = [p.port for p in open_ports]
            print(f"开放端口: {', '.join(map(str, sorted(port_nums)))}")
        
        # 计算速度
        port_count = int(ports.split('-')[1]) - int(ports.split('-')[0]) + 1
        speed = port_count / elapsed if elapsed > 0 else 0
        print(f"⚡ 扫描速度: {speed:.0f} 端口/秒")
        
        return {
            'method': 'Python',
            'elapsed': elapsed,
            'ports': [p.port for p in open_ports],
            'speed': speed
        }
        
    except Exception as e:
        elapsed = time.time() - start
        print(f"\n❌ 扫描失败: {e}")
        return None


async def test_integrated_scanner(target: str, ports: str):
    """使用集成扫描器测试（自动选择最佳方法）"""
    print(f"\n{'='*60}")
    print("方法3: 集成扫描器 (自动选择)")
    print(f"{'='*60}")
    
    scanner = get_port_scanner()
    
    print("开始扫描...")
    
    start = time.time()
    
    try:
        open_ports = await scanner.scan_ports(target, ports, 'syn', 120)
        
        elapsed = time.time() - start
        
        print(f"\n✅ 扫描完成!")
        print(f"⏱️  耗时: {elapsed:.2f} 秒")
        print(f"📊 发现端口: {len(open_ports)} 个")
        
        if open_ports:
            port_nums = [p.port for p in open_ports]
            print(f"开放端口: {', '.join(map(str, sorted(port_nums)))}")
        
        # 计算速度
        port_count = int(ports.split('-')[1]) - int(ports.split('-')[0]) + 1
        speed = port_count / elapsed if elapsed > 0 else 0
        print(f"⚡ 扫描速度: {speed:.0f} 端口/秒")
        
        return {
            'method': '集成',
            'elapsed': elapsed,
            'ports': [p.port for p in open_ports],
            'speed': speed
        }
        
    except Exception as e:
        elapsed = time.time() - start
        print(f"\n❌ 扫描失败: {e}")
        return None


async def main():
    """主函数"""
    print("\n" + "="*60)
    print("端口扫描方法对比测试")
    print("="*60)
    
    # 测试参数
    target = input("\n请输入目标IP (默认: 127.0.0.1): ").strip() or "127.0.0.1"
    ports = input("请输入端口范围 (默认: 1-1000): ").strip() or "1-1000"
    
    print(f"\n目标: {target}")
    print(f"端口: {ports}")
    
    # 运行测试
    results = []
    
    # 测试1: nmap直接
    result1 = await test_nmap_direct(target, ports)
    if result1:
        results.append(result1)
    
    await asyncio.sleep(2)
    
    # 测试2: Python扫描器
    result2 = await test_python_scanner(target, ports)
    if result2:
        results.append(result2)
    
    await asyncio.sleep(2)
    
    # 测试3: 集成扫描器
    result3 = await test_integrated_scanner(target, ports)
    if result3:
        results.append(result3)
    
    # 对比总结
    print("\n\n" + "="*60)
    print("对比总结")
    print("="*60)
    
    if not results:
        print("\n❌ 所有测试都失败了")
        return
    
    # 按速度排序
    results.sort(key=lambda x: x['elapsed'])
    
    print("\n速度排名:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['method']}")
        print(f"   ⏱️  耗时: {result['elapsed']:.2f}秒")
        print(f"   ⚡ 速度: {result['speed']:.0f}端口/秒")
        print(f"   📊 端口: {len(result['ports'])}个")
    
    # 准确率对比
    if len(results) >= 2:
        print("\n准确率对比:")
        base_ports = set(results[0]['ports'])
        for result in results[1:]:
            ports_set = set(result['ports'])
            match_rate = len(base_ports & ports_set) / len(base_ports | ports_set) * 100 if base_ports | ports_set else 0
            print(f"  {result['method']} vs {results[0]['method']}: {match_rate:.1f}% 匹配")
    
    # 推荐
    print("\n" + "="*60)
    print("推荐方案")
    print("="*60)
    
    fastest = results[0]
    print(f"""
✅ 最快方法: {fastest['method']}
   • 速度: {fastest['speed']:.0f} 端口/秒
   • 耗时: {fastest['elapsed']:.2f} 秒
   
💡 建议:
   1. 以管理员权限运行 → 使用nmap (最快最准)
   2. 普通权限运行 → 自动fallback到Python
   3. 使用集成扫描器 → 自动选择最佳方法
    """)


if __name__ == "__main__":
    asyncio.run(main())
