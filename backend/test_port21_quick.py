#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试端口21
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.port_scanner import get_port_scanner


async def main():
    """主函数"""
    print("\n测试端口21...")
    
    target = "10.129.100.169"
    scanner = get_port_scanner()
    
    # 只扫描端口21
    results = await scanner.scan_ports(target, "21", 'connect', timeout=10)
    
    if results:
        print(f"✅ 端口21开放: {results[0].service}")
    else:
        print(f"❌ 端口21未检测到")
    
    # 再测试一下21-25范围
    print("\n测试端口21-25...")
    results2 = await scanner.scan_ports(target, "21-25", 'connect', timeout=10)
    
    if results2:
        print(f"✅ 发现 {len(results2)} 个端口:")
        for p in results2:
            print(f"  • {p.port} - {p.service}")
    else:
        print(f"❌ 未发现开放端口")


if __name__ == "__main__":
    asyncio.run(main())
