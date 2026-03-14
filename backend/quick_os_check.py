"""
快速检测操作系统
"""
import subprocess
import re

HTB_IP = "10.129.100.29"

print("检测操作系统...")

# 方法1: TTL值（最快最准）
try:
    result = subprocess.run(
        ['ping', '-n', '1', HTB_IP],
        capture_output=True,
        text=True,
        timeout=3
    )
    
    ttl_match = re.search(r'TTL=(\d+)', result.stdout, re.IGNORECASE)
    if ttl_match:
        ttl = int(ttl_match.group(1))
        print(f"TTL值: {ttl}")
        
        if ttl <= 64:
            print(f"✅ 操作系统: Linux/Unix")
        elif ttl <= 128:
            print(f"✅ 操作系统: Windows")
        else:
            print(f"✅ 操作系统: 网络设备")
except Exception as e:
    print(f"Ping失败: {e}")

# 方法2: FTP Banner
try:
    from ftplib import FTP
    ftp = FTP(timeout=3)
    ftp.connect(HTB_IP, 21)
    banner = ftp.getwelcome()
    print(f"\nFTP Banner: {banner}")
    
    if 'vsftpd' in banner.lower():
        print(f"✅ 确认: Linux (vsftpd是Linux专用)")
    
    ftp.quit()
except:
    pass
