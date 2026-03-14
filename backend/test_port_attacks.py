#!/usr/bin/env python3
"""
测试端口攻击API
"""

import requests
import json

API_BASE = "http://localhost:8000"

def test_ftp_api():
    """测试FTP API"""
    print("\n" + "="*60)
    print("测试 FTP API")
    print("="*60)
    
    # 测试一个不存在的主机（应该快速失败）
    data = {
        "host": "192.168.1.254",
        "port": 21,
        "timeout": 2
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/ftp/exploit", json=data, timeout=5)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {e}")

def test_ssh_api():
    """测试SSH API"""
    print("\n" + "="*60)
    print("测试 SSH API")
    print("="*60)
    
    data = {
        "host": "192.168.1.254",
        "port": 22,
        "timeout": 2
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/ssh/exploit", json=data, timeout=5)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {e}")

def test_database_api():
    """测试数据库API"""
    print("\n" + "="*60)
    print("测试 MySQL API")
    print("="*60)
    
    data = {
        "host": "192.168.1.254",
        "port": 3306,
        "db_type": "mysql",
        "timeout": 2
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/database/exploit", json=data, timeout=5)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {e}")

def test_telnet_api():
    """测试Telnet API（已存在）"""
    print("\n" + "="*60)
    print("测试 Telnet API")
    print("="*60)
    
    data = {
        "host": "192.168.1.254",
        "port": 23,
        "username": "root",
        "password": "",
        "timeout": 2
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/telnet/exploit", json=data, timeout=5)
        result = response.json()
        print(f"状态码: {response.status_code}")
        print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"错误: {e}")

def main():
    print("="*60)
    print("端口攻击API测试")
    print("="*60)
    print("注意: 使用不存在的主机进行测试，应该快速返回失败")
    print("如果服务器未启动，请先运行: python main.py")
    
    # 测试所有API
    test_telnet_api()
    test_ftp_api()
    test_ssh_api()
    test_database_api()
    
    print("\n" + "="*60)
    print("测试完成!")
    print("="*60)
    print("\n提示:")
    print("- 如果看到 'Connection refused' 或 'timeout' 是正常的")
    print("- 如果看到 'Connection error' 说明服务器未启动")
    print("- 如果看到 '需要安装xxx库' 说明缺少依赖")
    print("- 所有API都应该返回JSON格式的响应")

if __name__ == "__main__":
    main()
