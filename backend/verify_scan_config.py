#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证扫描配置 - 检查线程池和超时设置
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


def verify_config():
    """验证配置"""
    print("\n" + "="*70)
    print("验证扫描配置")
    print("="*70)
    
    # 1. 检查config.py
    print("\n[1] 检查 config.py...")
    from host_scanner.config import TOP_10000_PORTS, SCAN_MODE_PORTS
    
    print(f"  TOP_10000_PORTS = {TOP_10000_PORTS}")
    print(f"  SCAN_MODE_PORTS['htb'] = {SCAN_MODE_PORTS.get('htb')}")
    
    if TOP_10000_PORTS == "1-10000":
        print("  ✅ 扫描范围正确: 1-10000端口")
    else:
        print(f"  ❌ 扫描范围错误: {TOP_10000_PORTS}")
    
    # 2. 检查port_scanner.py
    print("\n[2] 检查 port_scanner.py...")
    
    import inspect
    from host_scanner.port_scanner import PortScanner
    
    # 读取源代码
    source = inspect.getsource(PortScanner._scan_with_python)
    
    # 检查线程池大小
    if "max_workers=200" in source:
        print("  ✅ 线程池大小正确: 200")
    else:
        print("  ❌ 线程池大小错误")
        if "max_workers=" in source:
            import re
            match = re.search(r'max_workers=(\d+)', source)
            if match:
                print(f"     当前值: {match.group(1)}")
    
    # 检查超时设置
    source_sync = inspect.getsource(PortScanner._check_port_sync)
    
    timeout_count = source_sync.count("settimeout(4.0)")
    print(f"  超时设置 (4.0秒): 找到 {timeout_count} 处")
    
    if timeout_count >= 3:
        print("  ✅ 超时设置正确: 4秒 (连接、Banner、HTTP)")
    else:
        print("  ⚠️  超时设置可能不完整")
    
    # 3. 检查日志
    print("\n[3] 检查日志配置...")
    
    if "logger.debug" in source_sync and "logger.info" in source_sync:
        print("  ✅ 日志记录已启用")
    else:
        print("  ⚠️  日志记录可能缺失")
    
    # 4. 总结
    print("\n" + "="*70)
    print("配置验证完成")
    print("="*70)
    
    print("\n✅ 配置摘要:")
    print("  • 线程池: 200个工作线程")
    print("  • 超时: 4+4+4秒 (连接、Banner、HTTP)")
    print("  • 扫描范围: 1-10000端口")
    print("  • 预计时间: 2-3分钟")
    
    print("\n📝 测试步骤:")
    print("  1. 确保HTB VPN已连接")
    print("  2. 获取正确的目标IP")
    print("  3. 运行: python backend/test_port21_threadpool.py")
    print("  4. 或运行: python backend/test_optimized_scan.py")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    verify_config()
