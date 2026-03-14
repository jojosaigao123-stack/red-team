"""
直接测试指定HTB靶机的FTP版本获取
"""
import sys
sys.path.insert(0, '.')

from ftplib import FTP
from ftp_api import extract_ftp_version
import socket

HTB_IP = "10.129.100.29"

print("=" * 70)
print(f"测试HTB靶机: {HTB_IP}")
print("=" * 70)

try:
    # 步骤1: 检查端口21
    print(f"\n[1/4] 检查端口21是否开放...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    result = sock.connect_ex((HTB_IP, 21))
    sock.close()
    
    if result != 0:
        print(f"❌ 端口21未开放或无法连接")
        print(f"   错误代码: {result}")
        exit(1)
    
    print(f"✅ 端口21开放")
    
    # 步骤2: 连接FTP
    print(f"\n[2/4] 连接FTP服务器...")
    ftp = FTP(timeout=10)
    ftp.connect(HTB_IP, 21)
    print(f"✅ 连接成功")
    
    # 步骤3: 获取Banner
    print(f"\n[3/4] 获取FTP Banner...")
    banner = ftp.getwelcome()
    
    print(f"\n{'='*70}")
    print(f"📋 FTP Banner:")
    print(f"{'='*70}")
    print(f"{banner}")
    print(f"{'='*70}")
    
    # 步骤4: 提取版本
    print(f"\n[4/4] 提取版本信息...")
    version = extract_ftp_version(banner)
    
    if version:
        print(f"\n{'='*70}")
        print(f"✅ 成功提取版本信息！")
        print(f"{'='*70}")
        print(f"📌 服务版本: {version}")
        print(f"{'='*70}")
    else:
        print(f"\n⚠️  无法从banner中提取版本")
        print(f"   Banner内容: {banner}")
        print(f"   可能需要添加新的正则表达式模式")
    
    # 额外测试: 匿名登录
    print(f"\n[额外] 测试匿名登录...")
    try:
        ftp.login('anonymous', '')
        print(f"✅ 匿名登录成功")
        
        # 获取当前目录
        try:
            pwd = ftp.pwd()
            print(f"📁 当前目录: {pwd}")
        except:
            pass
        
        # 列出文件
        try:
            files = ftp.nlst()
            print(f"📁 文件列表 ({len(files)}个):")
            for f in files[:10]:
                print(f"   • {f}")
            if len(files) > 10:
                print(f"   ... 还有 {len(files)-10} 个文件")
        except Exception as e:
            print(f"⚠️  无法列出文件: {e}")
        
        ftp.quit()
        
    except Exception as e:
        print(f"❌ 匿名登录失败: {e}")
    
    # 最终总结
    print(f"\n{'='*70}")
    print(f"测试完成！")
    print(f"{'='*70}")
    print(f"目标: {HTB_IP}:21")
    print(f"Banner: {banner}")
    print(f"版本: {version if version else '无法提取'}")
    print(f"{'='*70}")
    
    if version:
        print(f"\n✅ 版本提取功能正常工作！")
        print(f"   在Web界面攻击FTP时会显示: 📌 服务版本: {version}")
    
except socket.timeout:
    print(f"\n❌ 连接超时")
    print(f"   可能原因:")
    print(f"   1. VPN未连接")
    print(f"   2. 靶机未启动")
    print(f"   3. 网络问题")
    
except ConnectionRefusedError:
    print(f"\n❌ 连接被拒绝")
    print(f"   端口21可能未开放FTP服务")
    
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print(f"\n{'='*70}")
