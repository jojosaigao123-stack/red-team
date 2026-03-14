#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Python端口扫描器 - 不需要管理员权限
使用TCP Connect + Banner抓取验证
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("Python端口扫描器测试（不需要管理员权限）")
    print("="*70)
    
    target = "10.129.100.169"  # HTB target
    
    print(f"\n目标: {target}")
    print(f"方法: TCP Connect + Banner抓取")
    print(f"原理: 连接成功 + 收到响应 = 真实服务")
    print(f"权限: 不需要管理员权限")
    
    scanner = get_port_scanner()
    
    # 测试端口
    test_ports = "21,22,23,25,53,80,110,135,139,143,443,445,3306,3389,5985,8080,8443"
    
    print(f"\n测试端口: {test_ports}")
    print(f"已知真实端口: 未知，扫描后查看")
    
    print(f"\n{'='*70}")
    print("开始扫描...")
    print(f"{'='*70}\n")
    
    # 扫描
    results = await scanner.scan_ports(target, test_ports, 'connect', timeout=60)
    
    # 结果分析
    print(f"\n{'='*70}")
    print("扫描结果")
    print(f"{'='*70}\n")
    
    if results:
        print(f"发现 {len(results)} 个开放端口:\n")
        for port_obj in sorted(results, key=lambda x: x.port):
            print(f"  • {port_obj.port:5d} - {port_obj.service:20s}")
    else:
        print("未发现开放端口")
    
    # 准确率分析
    print(f"\n{'='*70}")
    print("扫描总结")
    print(f"{'='*70}\n")
    
    open_ports = [p.port for p in results]
    test_port_list = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 3306, 3389, 5985, 8080, 8443]
    
    print(f"扫描端口总数: {len(test_port_list)}")
    print(f"发现开放端口: {len(open_ports)}")
    print(f"关闭/过滤端口: {len(test_port_list) - len(open_ports)}")
    
    if len(open_ports) > 0:
        print(f"\n✅ 扫描完成")
        print(f"\nPython扫描器特点:")
        print(f"  • 使用TCP Connect扫描（不需要管理员权限）")
        print(f"  • 通过Banner抓取验证端口真实性")
        print(f"  • 只报告有数据通信的端口")
    else:
        print(f"\n⚠️  未发现开放端口")
        print(f"可能原因:")
        print(f"  • 目标主机不在线")
        print(f"  • 网络不通（VPN断开）")
        print(f"  • 防火墙阻止连接")
        print(f"  • 扫描的端口都未开放")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
