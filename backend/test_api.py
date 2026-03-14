#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试API连接
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    """测试API端点"""
    print("测试API连接...")
    print("=" * 60)
    
    # 测试主机扫描API
    endpoints = [
        ("POST", "/api/host-scan/start"),
        ("GET", "/api/host-scan/test-scan-id/status"),
        ("POST", "/api/host-scan/test-scan-id/stop"),
        ("GET", "/api/host-scan/test-scan-id/results"),
    ]
    
    for method, path in endpoints:
        url = BASE_URL + path
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            else:
                # POST请求需要数据
                if "start" in path:
                    data = {
                        "target": "127.0.0.1",
                        "config": {
                            "scan_mode": "quick",
                            "enable_service_detection": True,
                            "enable_os_detection": False
                        }
                    }
                    response = requests.post(url, json=data, timeout=5)
                else:
                    response = requests.post(url, timeout=5)
            
            print(f"✅ {method:6} {path:40} -> {response.status_code}")
            
            # 如果是404，说明端点不存在
            if response.status_code == 404:
                print(f"   ⚠️  端点不存在！请重启服务器")
            
        except requests.exceptions.ConnectionError:
            print(f"❌ {method:6} {path:40} -> 连接失败")
            print(f"   ⚠️  服务器未运行！请启动: python main.py")
            break
        except Exception as e:
            print(f"❌ {method:6} {path:40} -> 错误: {e}")
    
    print("=" * 60)

if __name__ == "__main__":
    test_api()
