"""
测试FTP API版本显示功能
"""
import requests
import json

API_BASE = "http://localhost:8000"

print("=" * 60)
print("测试FTP API版本显示功能")
print("=" * 60)

# 检查服务器是否运行
try:
    response = requests.get(f"{API_BASE}/", timeout=2)
    print("✅ 服务器正在运行")
except:
    print("❌ 服务器未运行，请先启动: python backend/main.py")
    exit(1)

# 测试FTP exploit端点
print("\n请输入HTB靶机IP（测试FTP攻击）: ", end="")
htb_ip = input().strip()

if not htb_ip:
    print("未输入IP，退出测试")
    exit(0)

print(f"\n正在攻击 {htb_ip}:21 ...")

try:
    response = requests.post(
        f"{API_BASE}/api/ftp/exploit",
        json={
            "host": htb_ip,
            "port": 21,
            "timeout": 10
        },
        timeout=30
    )
    
    result = response.json()
    
    print("\n" + "=" * 60)
    print("API响应:")
    print("=" * 60)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    print("\n" + "=" * 60)
    print("关键字段检查:")
    print("=" * 60)
    
    if result.get("success"):
        print("✅ 攻击成功")
        
        if "version" in result:
            print(f"✅ 包含version字段: {result['version']}")
        else:
            print("❌ 缺少version字段")
        
        if "banner" in result:
            print(f"✅ 包含banner字段: {result['banner']}")
        else:
            print("⚠️  缺少banner字段（可选）")
        
        if "credentials" in result:
            print(f"✅ 包含credentials字段")
        
        if "host" in result:
            print(f"✅ 包含host字段: {result['host']}")
        else:
            print("⚠️  缺少host字段")
        
        if "port" in result:
            print(f"✅ 包含port字段: {result['port']}")
        else:
            print("⚠️  缺少port字段")
    else:
        print(f"❌ 攻击失败: {result.get('message', result.get('error'))}")
    
except Exception as e:
    print(f"❌ 请求失败: {e}")

print("\n" + "=" * 60)
