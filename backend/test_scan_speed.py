#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
端口扫描速度测试
对比nmap和Python扫描器的速度和准确率
"""

import asyncio
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner


async def test_scan_speed(target: str, ports: str, scan_name: str):
    """测试扫描速度"""
    scanner = get_port_scanner()
    
    print(f"\n{'='*60}")
    print(f"测试: {scan_name}")
    print(f"目标: {target}")
    print(f"端口: {ports}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        open_ports = await scanner.scan_ports(target, ports, 'syn', timeout=120)
        
        elapsed = time.time() - start_time
        
        print(f"\n✅ 扫描完成!")
        print(f"⏱️  耗时: {elapsed:.2f} 秒")
        print(f"📊 发现端口: {len(open_ports)} 个")
        
        if open_ports:
            print(f"\n开放端口:")
            for port in sorted(open_ports, key=lambda p: p.port)[:20]:
                service = port.service or 'unknown'
                print(f"  • {port.port:5d} - {service}")
            
            if len(open_ports) > 20:
                print(f"  ... 还有 {len(open_ports) - 20} 个端口")
        
        # 计算速度
        port_count = len(ports.split(',')) if ',' in ports else (
            int(ports.split('-')[1]) - int(ports.split('-')[0]) + 1 if '-' in ports else 1
        )
        speed = port_count / elapsed if elapsed > 0 else 0
        print(f"\n⚡ 扫描速度: {speed:.0f} 端口/秒")
        
        return {
            'elapsed': elapsed,
            'ports_found': len(open_ports),
            'speed': speed,
            'success': True
        }
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n❌ 扫描失败: {e}")
        print(f"⏱️  耗时: {elapsed:.2f} 秒")
        return {
            'elapsed': elapsed,
            'ports_found': 0,
            'speed': 0,
            'success': False,
            'error': str(e)
        }


async def main():
    """主函数"""
    print("\n" + "="*60)
    print("端口扫描速度测试")
    print("="*60)
    
    # 测试目标
    targets = [
        ("127.0.0.1", "1-100", "本地快速扫描 (100端口)"),
        ("127.0.0.1", "1-1000", "本地标准扫描 (1000端口)"),
        ("10.129.100.29", "1-1000", "HTB靶机扫描 (1000端口)"),
    ]
    
    results = []
    
    for target, ports, name in targets:
        result = await test_scan_speed(target, ports, name)
        results.append((name, result))
        await asyncio.sleep(1)  # 短暂休息
    
    # 总结
    print("\n\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    for name, result in results:
        if result['success']:
            print(f"\n{name}:")
            print(f"  ⏱️  耗时: {result['elapsed']:.2f}秒")
            print(f"  📊 端口: {result['ports_found']}个")
            print(f"  ⚡ 速度: {result['speed']:.0f}端口/秒")
        else:
            print(f"\n{name}:")
            print(f"  ❌ 失败: {result.get('error', 'Unknown')}")
    
    print("\n" + "="*60)
    print("优化说明")
    print("="*60)
    print("""
1. nmap优化:
   • -T5 (最快速度)
   • --min-rate 1000 (最小发包速率)
   • --max-retries 1 (减少重试)
   • --max-rtt-timeout 200ms (更短超时)

2. Python扫描器优化:
   • 并发数: 200 → 1000
   • 超时: 2秒 → 0.5秒
   • 简化验证逻辑

3. 预期速度:
   • nmap: 500-2000 端口/秒
   • Python: 200-500 端口/秒
    """)


if __name__ == "__main__":
    asyncio.run(main())
