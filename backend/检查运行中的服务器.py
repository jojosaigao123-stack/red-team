#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查运行中的服务器
"""

import requests
import json

print("=" * 60)
print("检查运行中的服务器")
print("=" * 60)

BASE_URL = "http://localhost:8000"

# 测试基本连接
print("\n[1/3] 测试服务器连接...")
try:
    response = requests.get(BASE_URL, timeout=5)
    print(f"OK - 服务器运行中 (状态码: {response.status_code})")
except Exception as e:
    print(f"FAIL - 服务器未运行: {e}")
    exit(1)

# 测试主机扫描API
print("\n[2/3] 测试主机扫描API...")
try:
    response = requests.post(
        f"{BASE_URL}/api/host-scan/start",
        json={"target": "127.0.0.1", "config": {"scan_mode": "quick"}},
        timeout=5
    )
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.text[:200]}")
    
    if response.status_code == 404:
        print("\nFAIL - API端点不存在 (404)")
        print("可能原因:")
        print("1. 服务器未重启")
        print("2. 导入失败")
        print("3. 代码有语法错误")
    elif response.status_code == 500:
        print("\nWARN - API端点存在但执行出错 (500)")
        print("这是正常的，说明端点已注册")
    else:
        print("\nOK - API端点正常工作")
        
except Exception as e:
    print(f"FAIL - 请求失败: {e}")

# 测试文档页面
print("\n[3/3] 检查API文档...")
try:
    response = requests.get(f"{BASE_URL}/docs", timeout=5)
    if response.status_code == 200:
        # 检查文档中是否有host-scan
        if 'host-scan' in response.text:
            print("OK - API文档中包含 host-scan 端点")
        else:
            print("FAIL - API文档中没有 host-scan 端点")
            print("说明API端点未注册")
    else:
        print(f"WARN - 无法访问API文档 (状态码: {response.status_code})")
except Exception as e:
    print(f"FAIL - {e}")

print("\n" + "=" * 60)
