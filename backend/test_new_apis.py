#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新增的攻击API
验证SSH、SMB、WinRM API是否正常工作
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_api_endpoint(name, endpoint, data):
    """测试API端点"""
    print(f"\n{'='*60}")
    print(f"测试: {name}")
    print(f"{'='*60}")
    print(f"端点: POST {endpoint}")
    print(f"数据: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(f"{BASE_URL}{endpoint}", json=data, timeout=5)
        print(f"\n状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            print("✅ API正常工作")
            return True
        else:
            print(f"❌ API返回错误: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保服务器正在运行")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "🔥"*30)
    print("新增攻击API测试")
    print("🔥"*30)
    
    # 测试用的假目标（不会真正连接）
    test_host = "192.168.1.100"
    
    tests = [
        ("SSH攻击API", "/api/ssh/exploit", {
            "host": test_host,
            "port": 22,
            "username": "root",
            "password": "test",
            "timeout": 2
        }),
        
        ("SMB攻击API", "/api/windows/smb/exploit", {
            "host": test_host,
            "port": 445,
            "timeout": 2
        }),
        
        ("WinRM攻击API", "/api/windows/winrm/exploit", {
            "host": test_host,
            "port": 5985,
            "timeout": 2
        }),
        
        ("RDP检测API", "/api/windows/rdp/exploit", {
            "host": test_host,
            "port": 3389,
            "timeout": 2
        }),
    ]
    
    results = []
    for name, endpoint, data in tests:
        result = test_api_endpoint(name, endpoint, data)
        results.append((name, result))
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    for name, result in results:
        status = "✅ 可用" if result else "❌ 不可用"
        print(f"{name:20} {status}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print("\n" + "="*60)
    print(f"总计: {passed}/{total} 个API可用")
    print("="*60)
    
    if passed == total:
        print("\n🎉 所有新增API都正常工作！")
        print("\n可以开始使用以下攻击功能:")
        print("  ✅ SSH攻击 (端口22)")
        print("  ✅ SMB攻击 (端口445)")
        print("  ✅ WinRM攻击 (端口5985)")
        print("  ✅ RDP检测 (端口3389)")
    else:
        print("\n⚠️  部分API不可用，请检查服务器日志")


if __name__ == "__main__":
    main()
