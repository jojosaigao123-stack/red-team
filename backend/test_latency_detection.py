#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速验证网络延迟检测功能
"""

import sys
import os

# 修复Windows控制台编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from host_scanner.port_scanner import PortScanner


def test_latency_detection():
    """测试网络延迟检测功能"""
    scanner = PortScanner()
    
    # 测试本地
    print("\n=== Test 1: Local (127.0.0.1) ===")
    latency = scanner._measure_network_latency("127.0.0.1")
    print(f"Measured timeout: {latency:.2f}s")
    
    # 测试公网（如果可达）
    print("\n=== Test 2: Public (8.8.8.8 - Google DNS) ===")
    try:
        latency = scanner._measure_network_latency("8.8.8.8")
        print(f"Measured timeout: {latency:.2f}s")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n=== Summary ===")
    print("The scanner now automatically adjusts timeout based on network quality:")
    print("  - Fast network (<0.5s):     0.5-0.8s timeout, 500-1000 workers")
    print("  - Normal network (<2s):     1.5-2.0s timeout, 300-500 workers")
    print("  - Slow network (<5s):       3.0-4.0s timeout, 200-300 workers")
    print("  - Very slow network (>5s):  measured*1.5 timeout, 100 workers max")


if __name__ == "__main__":
    test_latency_detection()
