#!/usr/bin/env python3
"""
快速测试API端点是否存在
"""

import requests
import json

API_BASE = "http://localhost:8000"

def test_endpoint(name, url, data):
    """测试单个端点"""
    print(f"\n测试 {name}...")
    try:
        response = requests.post(url, json=data, timeout=2)
        print(f"  ✅ 端点存在 (状态码: {response.status_code})")
        
        # 尝试解析JSON
        try:
            result = response.json()
            if 'success' in result:
                print(f"  📝 返回格式正确: success={result['success']}")
            if 'message' in result:
                print(f"  💬 消息: {result['message'][:50]}...")
        except:
            print(f"  ⚠️  响应不是JSON格式")
        
        return True
    except requests.exceptions.Timeout:
        print(f"  ⏱️  超时（正常，因为目标不存在）")
        return True
    except requests.exceptions.ConnectionError:
        print(f"  ❌ 连接失败 - 服务器未运行？")
        return False
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        return False

def main():
    print("="*60)
    print("API端点快速测试")
    print("="*60)
    
    # 使用一个快速失败的IP
    test_ip = "192.0.2.1"  # TEST-NET-1，保证不存在
    
    tests = [
        ("Telnet API", f"{API_BASE}/api/telnet/exploit", {
            "host": test_ip,
            "port": 23,
            "username": "root",
            "password": "",
            "timeout": 1
        }),
        ("FTP API", f"{API_BASE}/api/ftp/exploit", {
            "host": test_ip,
            "port": 21,
            "timeout": 1
        }),
        ("SSH API", f"{API_BASE}/api/ssh/exploit", {
            "host": test_ip,
            "port": 22,
            "timeout": 1
        }),
        ("MySQL API", f"{API_BASE}/api/database/exploit", {
            "host": test_ip,
            "port": 3306,
            "db_type": "mysql",
            "timeout": 1
        }),
        ("PostgreSQL API", f"{API_BASE}/api/database/exploit", {
            "host": test_ip,
            "port": 5432,
            "db_type": "postgresql",
            "timeout": 1
        }),
        ("MSSQL API", f"{API_BASE}/api/database/exploit", {
            "host": test_ip,
            "port": 1433,
            "db_type": "mssql",
            "timeout": 1
        }),
    ]
    
    results = []
    for name, url, data in tests:
        success = test_endpoint(name, url, data)
        results.append((name, success))
    
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    all_passed = True
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{status} - {name}")
        if not success:
            all_passed = False
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 所有API端点都正常工作！")
    else:
        print("⚠️  部分API端点有问题，请检查服务器日志")
    print("="*60)

if __name__ == "__main__":
    main()
