#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试主机扫描API端点
"""

import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_api_endpoints():
    """测试所有主机扫描API端点"""
    
    print("=" * 60)
    print("测试主机扫描API端点")
    print("=" * 60)
    print()
    
    # 测试1: 启动扫描
    print("[测试1] POST /api/host-scan/start")
    try:
        response = requests.post(
            f"{API_BASE}/api/host-scan/start",
            json={
                "target": "127.0.0.1",
                "config": {
                    "scan_mode": "quick",
                    "enable_service_detection": True,
                    "enable_os_detection": True,
                    "enable_cve_scan": False
                }
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            scan_id = data.get('scan_id')
            print(f"  ✅ 成功: {response.status_code}")
            print(f"  扫描ID: {scan_id}")
            print()
            
            # 等待一下让扫描开始
            time.sleep(2)
            
            # 测试2: 获取扫描状态
            print("[测试2] GET /api/host-scan/{scan_id}/status")
            try:
                status_response = requests.get(
                    f"{API_BASE}/api/host-scan/{scan_id}/status",
                    timeout=10
                )
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    print(f"  ✅ 成功: {status_response.status_code}")
                    print(f"  阶段: {status_data.get('phase')}")
                    print(f"  进度: {status_data.get('progress')}%")
                    print()
                else:
                    print(f"  ❌ 失败: {status_response.status_code}")
                    print(f"  响应: {status_response.text}")
                    print()
            except Exception as e:
                print(f"  ❌ 错误: {e}")
                print()
            
            # 测试3: 获取扫描结果
            print("[测试3] GET /api/host-scan/{scan_id}/results")
            try:
                results_response = requests.get(
                    f"{API_BASE}/api/host-scan/{scan_id}/results",
                    timeout=10
                )
                if results_response.status_code == 200:
                    results_data = results_response.json()
                    print(f"  ✅ 成功: {results_response.status_code}")
                    print(f"  目标: {results_data.get('target')}")
                    print(f"  状态: {results_data.get('status')}")
                    print(f"  开放端口: {len(results_data.get('open_ports', []))}")
                    print()
                else:
                    print(f"  ❌ 失败: {results_response.status_code}")
                    print(f"  响应: {results_response.text}")
                    print()
            except Exception as e:
                print(f"  ❌ 错误: {e}")
                print()
            
            # 测试4: 停止扫描
            print("[测试4] POST /api/host-scan/{scan_id}/stop")
            try:
                stop_response = requests.post(
                    f"{API_BASE}/api/host-scan/{scan_id}/stop",
                    timeout=10
                )
                if stop_response.status_code == 200:
                    print(f"  ✅ 成功: {stop_response.status_code}")
                    print(f"  消息: {stop_response.json().get('message')}")
                    print()
                else:
                    print(f"  ❌ 失败: {stop_response.status_code}")
                    print(f"  响应: {stop_response.text}")
                    print()
            except Exception as e:
                print(f"  ❌ 错误: {e}")
                print()
            
        else:
            print(f"  ❌ 失败: {response.status_code}")
            print(f"  响应: {response.text}")
            print()
            
    except requests.exceptions.ConnectionError:
        print("  ❌ 连接失败: 服务器未运行")
        print("  请先启动服务器: cd backend && python main.py")
        print()
        return False
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        print()
        return False
    
    print("=" * 60)
    print("测试完成")
    print("=" * 60)
    return True


if __name__ == "__main__":
    test_api_endpoints()
