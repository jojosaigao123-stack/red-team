"""
测试HTB靶机FTP版本获取
"""
import sys
sys.path.insert(0, '.')

from ftplib import FTP
from ftp_api import extract_ftp_version
import socket

print("=" * 70)
print("测试HTB靶机FTP版本获取")
print("=" * 70)

# HTB Meow靶机常见IP范围
htb_ips = [
    "10.129.1.17",    # 示例IP
    "10.129.100.28",  # 之前使用的IP
]

print("\n请输入HTB靶机IP（直接回车使用默认IP）: ", end="")
user_ip = input().strip()

if user_ip:
    htb_ips = [user_ip]

for htb_ip in htb_ips:
    print(f"\n{'='*70}")
    print(f"测试目标: {htb_ip}:21")
    print('='*70)
    
    try:
        # 测试端口是否开放
        print(f"[1/3] 检查端口21是否开放...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((htb_ip, 21))
        sock.close()
        
        if result != 0:
            print(f"❌ 端口21未开放或无法连接")
            continue
        
        print(f"✅ 端口21开放")
        
        # 连接FTP获取banner
        print(f"\n[2/3] 连接FTP服务器...")
        ftp = FTP(timeout=5)
        ftp.connect(htb_ip, 21)
        
        # 获取欢迎消息（banner）
        banner = ftp.getwelcome()
        print(f"✅ 连接成功")
        print(f"\n📋 FTP Banner:")
        print(f"   {banner}")
        
        # 提取版本
        print(f"\n[3/3] 提取版本信息...")
        version = extract_ftp_version(banner)
        
        if version:
            print(f"✅ 成功提取版本")
            print(f"\n" + "="*70)
            print(f"📌 服务版本: {version}")
            print("="*70)
        else:
            print(f"⚠️  无法从banner中提取版本")
            print(f"   Banner内容: {banner}")
        
        # 测试匿名登录
        print(f"\n[额外] 测试匿名登录...")
        try:
            ftp.login('anonymous', '')
            print(f"✅ 匿名登录成功")
            
            # 列出文件
            try:
                files = ftp.nlst()
                print(f"📁 文件列表 ({len(files)}个):")
                for f in files[:10]:
                    print(f"   • {f}")
            except:
                print(f"⚠️  无法列出文件")
            
            ftp.quit()
        except Exception as e:
            print(f"❌ 匿名登录失败: {e}")
        
        # 成功测试一个就退出
        print(f"\n✅ 测试完成！")
        break
        
    except socket.timeout:
        print(f"❌ 连接超时")
    except ConnectionRefusedError:
        print(f"❌ 连接被拒绝")
    except Exception as e:
        print(f"❌ 错误: {e}")

print("\n" + "="*70)
print("测试结束")
print("="*70)
