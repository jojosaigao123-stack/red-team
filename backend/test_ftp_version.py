"""
测试FTP版本提取功能
"""
import sys
sys.path.insert(0, '.')

from ftp_api import extract_ftp_version

# 测试各种FTP banner
test_cases = [
    ("220 (vsFTPd 3.0.3)", "vsftpd 3.0.3"),
    ("220 ProFTPD 1.3.5 Server", "ProFTPD 1.3.5"),
    ("220-FileZilla Server 0.9.60", "FileZilla Server 0.9.60"),
    ("220 Microsoft FTP Service Version 7.5", "Microsoft FTP 7.5"),
    ("220---------- Welcome to Pure-FTPd 1.0.49", "Pure-FTPd 1.0.49"),
    ("220 Welcome", None),  # 没有版本信息
]

print("=" * 60)
print("测试FTP版本提取功能")
print("=" * 60)

all_passed = True
for banner, expected in test_cases:
    result = extract_ftp_version(banner)
    status = "✅" if result == expected else "❌"
    
    if result != expected:
        all_passed = False
    
    print(f"\n{status} Banner: {banner}")
    print(f"   期望: {expected}")
    print(f"   结果: {result}")

print("\n" + "=" * 60)
if all_passed:
    print("✅ 所有测试通过！")
else:
    print("❌ 有测试失败")
print("=" * 60)

# 测试实际FTP连接（如果有HTB靶机）
print("\n\n尝试连接HTB靶机测试...")
print("请输入HTB靶机IP（直接回车跳过）: ", end="")
try:
    htb_ip = input().strip()
    if htb_ip:
        from ftplib import FTP
        print(f"\n连接到 {htb_ip}:21 ...")
        ftp = FTP(timeout=5)
        ftp.connect(htb_ip, 21)
        banner = ftp.getwelcome()
        version = extract_ftp_version(banner)
        
        print(f"\n✅ 连接成功！")
        print(f"📌 Banner: {banner}")
        print(f"📌 提取的版本: {version}")
        
        ftp.quit()
    else:
        print("跳过实际连接测试")
except Exception as e:
    print(f"❌ 连接失败: {e}")
