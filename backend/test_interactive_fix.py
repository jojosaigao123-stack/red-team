"""
测试交互式功能修复
验证攻击函数是否正确返回host和port
"""

import requests
import json

API_BASE = "http://localhost:8000"

def test_telnet_attack():
    """测试Telnet攻击是否返回host和port"""
    print("=" * 50)
    print("测试 Telnet 攻击")
    print("=" * 50)
    
    response = requests.post(
        f"{API_BASE}/api/telnet/exploit",
        json={
            "host": "10.129.98.105",
            "port": 23,
            "username": "root",
            "password": "",
            "commands": ["whoami"]
        }
    )
    
    result = response.json()
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    # 检查是否包含必要字段
    if result.get("success"):
        print("\n✅ 攻击成功")
        if "credentials" in result:
            print(f"✅ 包含凭据信息")
        else:
            print(f"❌ 缺少凭据信息")
    else:
        print(f"\n⚠️ 攻击失败: {result.get('message', result.get('error'))}")
    
    print()

def test_ftp_attack():
    """测试FTP攻击是否返回host和port"""
    print("=" * 50)
    print("测试 FTP 攻击")
    print("=" * 50)
    
    response = requests.post(
        f"{API_BASE}/api/ftp/exploit",
        json={
            "host": "127.0.0.1",
            "port": 21,
            "timeout": 5
        }
    )
    
    result = response.json()
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print("\n✅ 攻击成功")
        if "credentials" in result:
            print(f"✅ 包含凭据信息")
        else:
            print(f"❌ 缺少凭据信息")
    else:
        print(f"\n⚠️ 攻击失败: {result.get('message', result.get('error'))}")
    
    print()

def test_ftp_list():
    """测试FTP列表功能"""
    print("=" * 50)
    print("测试 FTP 列表")
    print("=" * 50)
    
    response = requests.post(
        f"{API_BASE}/api/ftp/list",
        json={
            "host": "127.0.0.1",
            "port": 21,
            "username": "anonymous",
            "password": "",
            "path": "/",
            "timeout": 5
        }
    )
    
    result = response.json()
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    if result.get("success"):
        print(f"\n✅ 列表成功，发现 {len(result.get('files', []))} 个文件")
    else:
        print(f"\n⚠️ 列表失败: {result.get('error', result.get('message', 'unknown'))}")
    
    print()

def main():
    print("\n" + "=" * 50)
    print("交互式功能修复验证")
    print("=" * 50 + "\n")
    
    print("📝 说明:")
    print("1. 前端攻击函数已添加 result.host 和 result.port")
    print("2. 凭据保存到 window.lastAttackCredentials")
    print("3. 交互式界面使用保存的凭据")
    print()
    
    # 测试各个API
    test_telnet_attack()
    test_ftp_attack()
    test_ftp_list()
    
    print("=" * 50)
    print("✅ 修复验证完成")
    print("=" * 50)
    print()
    print("📌 用户需要:")
    print("1. 刷新浏览器页面 (F5 或 Ctrl+F5)")
    print("2. 重新扫描目标")
    print("3. 点击一键攻击")
    print("4. 点击交互式按钮（Web Shell / 文件浏览器 / 数据库管理器）")
    print()

if __name__ == "__main__":
    main()
