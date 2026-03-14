#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试SMB命令执行功能
"""

import requests
import json

# 测试目标（HTB靶机）
HOST = "10.129.101.42"
USERNAME = "admin"
PASSWORD = ""  # 根据实际情况填写

def test_smb_execute():
    """测试SMB命令执行"""
    print("="*60)
    print("测试SMB命令执行")
    print("="*60)
    
    url = "http://localhost:5000/api/windows/smb/execute"
    
    # 测试命令
    commands = [
        "whoami",
        "hostname",
        "dir C:\\",
        "ipconfig"
    ]
    
    for command in commands:
        print(f"\n执行命令: {command}")
        print("-"*60)
        
        data = {
            "host": HOST,
            "username": USERNAME,
            "password": PASSWORD,
            "command": command,
            "timeout": 30
        }
        
        try:
            response = requests.post(url, json=data, timeout=35)
            result = response.json()
            
            if result.get('success'):
                print(f"✅ 成功!")
                print(f"输出:\n{result.get('output', '')}")
            else:
                print(f"❌ 失败: {result.get('error', 'Unknown error')}")
                if result.get('recommendation'):
                    print(f"建议: {result.get('recommendation')}")
                if result.get('manual_command'):
                    print(f"手动命令: {result.get('manual_command')}")
                    
        except Exception as e:
            print(f"❌ 请求失败: {e}")
    
    print("\n" + "="*60)


def test_winrm_execute():
    """测试WinRM命令执行"""
    print("\n" + "="*60)
    print("测试WinRM命令执行")
    print("="*60)
    
    url = "http://localhost:5000/api/windows/winrm/execute"
    
    # 测试命令
    commands = [
        "whoami",
        "hostname",
        "Get-ChildItem C:\\"
    ]
    
    for command in commands:
        print(f"\n执行命令: {command}")
        print("-"*60)
        
        data = {
            "host": HOST,
            "port": 5985,
            "username": USERNAME,
            "password": PASSWORD,
            "command": command,
            "timeout": 30
        }
        
        try:
            response = requests.post(url, json=data, timeout=35)
            result = response.json()
            
            if result.get('success'):
                print(f"✅ 成功!")
                print(f"输出:\n{result.get('output', '')}")
            else:
                print(f"❌ 失败: {result.get('error', 'Unknown error')}")
                    
        except Exception as e:
            print(f"❌ 请求失败: {e}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    print("\n🔥 SMB/WinRM命令执行测试\n")
    
    # 测试SMB
    test_smb_execute()
    
    # 测试WinRM
    test_winrm_execute()
    
    print("\n✅ 测试完成!")
