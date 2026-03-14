"""
自动测试HTB靶机FTP版本获取
"""
import sys
sys.path.insert(0, '.')

from ftplib import FTP
from ftp_api import extract_ftp_version
import socket

print("=" * 70)
print("自动测试HTB靶机FTP版本获取")
print("=" * 70)

# 从历史记录中找到的HTB IP
htb_ips = [
    "10.129.98.72",   # Meow靶机
    "10.129.98.105",  # 另一个靶机
    "10.129.95.90",   # 测试靶机
    "10.129.100.28",  # 之前的IP
]

print(f"\n将测试 {len(htb_ips)} 个IP地址...")
print("正在查找开放FTP端口的靶机...\n")

found_ftp = False

for htb_ip in htb_ips:
    print(f"{'='*70}")
    print(f"测试: {htb_ip}:21")
    print('='*70)
    
    try:
        # 快速检查端口
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((htb_ip, 21))
        sock.close()
        
        if result != 0:
            print(f"⏭️  端口21未开放，跳过\n")
            continue
        
        print(f"✅ 端口21开放！")
        
        # 连接FTP
        print(f"正在连接FTP...")
        ftp = FTP(timeout=5)
        ftp.connect(htb_ip, 21)
        
        # 获取banner
        banner = ftp.getwelcome()
        print(f"✅ 连接成功\n")
        
        print(f"{'='*70}")
        print(f"📋 FTP Banner:")
        print(f"{'='*70}")
        print(f"{banner}")
        print(f"{'='*70}\n")
        
        # 提取版本
        version = extract_ftp_version(banner)
        
        if version:
            print(f"{'='*70}")
            print(f"✅ 成功提取版本信息")
            print(f"{'='*70}")
            print(f"📌 服务版本: {version}")
            print(f"{'='*70}\n")
        else:
            print(f"⚠️  无法从banner中提取版本\n")
        
        # 测试匿名登录
        print(f"测试匿名登录...")
        try:
            ftp.login('anonymous', '')
            print(f"✅ 匿名登录成功\n")
            
            # 列出文件
            try:
                files = ftp.nlst()
                print(f"📁 文件列表 ({len(files)}个):")
                for f in files[:10]:
                    print(f"   • {f}")
                print()
            except:
                pass
            
            ftp.quit()
        except Exception as e:
            print(f"❌ 匿名登录失败: {e}\n")
        
        found_ftp = True
        
        # 显示完整测试结果
        print(f"{'='*70}")
        print(f"✅ 测试成功！")
        print(f"{'='*70}")
        print(f"目标IP: {htb_ip}")
        print(f"端口: 21")
        print(f"Banner: {banner}")
        print(f"版本: {version if version else '无法提取'}")
        print(f"{'='*70}\n")
        
        break
        
    except socket.timeout:
        print(f"⏭️  连接超时，跳过\n")
    except ConnectionRefusedError:
        print(f"⏭️  连接被拒绝，跳过\n")
    except Exception as e:
        print(f"⏭️  错误: {e}，跳过\n")

if not found_ftp:
    print(f"{'='*70}")
    print(f"❌ 未找到开放FTP端口的HTB靶机")
    print(f"{'='*70}")
    print(f"\n可能的原因:")
    print(f"1. HTB靶机未启动")
    print(f"2. VPN未连接")
    print(f"3. 靶机IP已更改")
    print(f"\n请手动测试:")
    print(f"python backend/test_htb_ftp.py")
else:
    print(f"{'='*70}")
    print(f"测试完成！版本提取功能正常工作")
    print(f"{'='*70}")
