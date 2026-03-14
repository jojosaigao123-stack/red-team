"""
测试OS类型功能
"""
import sys
sys.path.insert(0, '.')

from ftp_api import try_ftp_login

HTB_IP = "10.129.100.29"

print("=" * 70)
print("测试OS类型功能")
print("=" * 70)

result = try_ftp_login(HTB_IP, 21, 'anonymous', '', 10)

print("\nAPI返回结果:")
print("-" * 70)

if result['success']:
    print(f"✅ 登录成功")
    print(f"\n📌 服务版本: {result.get('version', 'N/A')}")
    print(f"🖥️  操作系统: {result.get('os_type', 'N/A')}")
    print(f"📋 Banner: {result.get('banner', 'N/A')}")
    
    print("\n完整返回数据:")
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))
else:
    print(f"❌ 失败: {result.get('error')}")

print("\n" + "=" * 70)
print("前端显示效果预览")
print("=" * 70)
print("""
┌─────────────────────────────────────────┐
│ ✅ FTP 攻击成功!                         │
├─────────────────────────────────────────┤
│ 🔑 凭据: anonymous / (空)               │
│                                         │
│ 📌 服务版本: vsftpd 3.0.3               │  ← 紫色框
│                                         │
│ 🖥️ 操作系统: UNIX Type: L8              │  ← 绿色框
│    (通过SYST命令获取)                    │
│                                         │
│ ▼ 查看Banner                            │
│                                         │
│ [🖥️ 打开Web Shell] [📁 打开文件浏览器]  │
└─────────────────────────────────────────┘
""")

print("=" * 70)
print("技术说明")
print("=" * 70)
print("""
SYST命令原理:
1. FTP协议标准命令（RFC 959）
2. 客户端发送: SYST\\r\\n
3. 服务器返回: 215 UNIX Type: L8
   - 215 = 成功响应码
   - UNIX = 操作系统类型
   - Type: L8 = 8-bit字节（标准Unix格式）

实现位置:
- 后端: backend/ftp_api.py - try_ftp_login()函数
- 前端: src/web/public/app.js - displayAttackResult()函数
""")
print("=" * 70)
