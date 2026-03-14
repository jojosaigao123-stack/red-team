"""
获取真实的系统信息 - 通过FTP登录后执行系统命令
"""
from ftplib import FTP
import sys
sys.path.insert(0, '.')
from telnetlib import Telnet

HTB_IP = "10.129.100.29"

print("=" * 70)
print("获取真实系统信息")
print("=" * 70)

# 方法1: 通过Telnet登录执行命令（最直接）
print("\n[方法1] Telnet登录获取系统信息")
print("-" * 70)
try:
    tn = Telnet(HTB_IP, 23, timeout=10)
    
    # 等待login提示
    tn.read_until(b"login: ", timeout=5)
    tn.write(b"root\n")
    
    # 等待密码提示（可能没有）
    try:
        response = tn.read_until(b"Password: ", timeout=2)
        tn.write(b"\n")
    except:
        pass
    
    # 等待shell提示符
    tn.read_until(b"# ", timeout=3)
    
    print("✅ Telnet登录成功！\n")
    
    # 执行系统信息命令
    commands = [
        ("uname -a", "内核信息"),
        ("cat /etc/os-release", "发行版信息"),
        ("cat /etc/issue", "系统版本"),
        ("hostname", "主机名"),
        ("cat /proc/version", "详细版本"),
    ]
    
    for cmd, desc in commands:
        print(f"\n{'='*70}")
        print(f"执行: {cmd} ({desc})")
        print('='*70)
        
        tn.write(f"{cmd}\n".encode('ascii'))
        
        # 读取输出
        try:
            output = tn.read_until(b"# ", timeout=3).decode('utf-8', errors='ignore')
            # 清理输出
            lines = output.split('\n')
            for line in lines[1:-1]:  # 跳过命令本身和提示符
                if line.strip() and not line.strip().endswith('#'):
                    print(line)
        except Exception as e:
            print(f"⚠️  读取失败: {e}")
    
    tn.close()
    print("\n✅ 成功获取真实系统信息！")
    
except ConnectionRefusedError:
    print("❌ Telnet端口未开放")
except Exception as e:
    print(f"❌ Telnet失败: {e}")
    print("\n尝试其他方法...")

# 方法2: 通过FTP的STAT命令获取系统信息
print("\n[方法2] FTP STAT命令获取服务器信息")
print("-" * 70)
try:
    ftp = FTP(timeout=5)
    ftp.connect(HTB_IP, 21)
    
    banner = ftp.getwelcome()
    print(f"FTP Banner: {banner}")
    
    ftp.login('anonymous', '')
    
    # 尝试STAT命令
    try:
        stat_output = ftp.sendcmd('STAT')
        print(f"\nSTAT输出:\n{stat_output}")
    except:
        pass
    
    # 尝试SYST命令（获取系统类型）
    try:
        syst_output = ftp.sendcmd('SYST')
        print(f"\nSYST输出: {syst_output}")
    except:
        pass
    
    # 查看是否有系统信息文件
    print("\n查找系统信息文件...")
    try:
        files = ftp.nlst()
        print(f"根目录文件: {files}")
        
        # 尝试读取可能包含系统信息的文件
        info_files = ['README', 'readme.txt', 'info.txt', 'system.txt']
        for filename in info_files:
            if filename in files or filename.lower() in [f.lower() for f in files]:
                print(f"\n尝试读取 {filename}...")
                try:
                    from io import BytesIO
                    data = BytesIO()
                    ftp.retrbinary(f'RETR {filename}', data.write)
                    content = data.getvalue().decode('utf-8', errors='ignore')
                    print(f"内容:\n{content[:500]}")
                except:
                    pass
    except:
        pass
    
    ftp.quit()
    
except Exception as e:
    print(f"❌ FTP方法失败: {e}")

# 方法3: 通过SSH登录（如果端口22开放）
print("\n[方法3] SSH登录获取系统信息")
print("-" * 70)
try:
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    result = sock.connect_ex((HTB_IP, 22))
    sock.close()
    
    if result == 0:
        print("SSH端口开放，但需要密钥或密码")
        print("提示: 如果有SSH凭据，可以使用:")
        print(f"  ssh root@{HTB_IP}")
        print(f"  然后执行: uname -a")
    else:
        print("SSH端口未开放")
        
except Exception as e:
    print(f"⚠️  {e}")

print("\n" + "=" * 70)
print("总结")
print("=" * 70)
print("如果Telnet登录成功，上面应该已经显示了真实的系统信息")
print("包括: 内核版本、发行版、主机名等")
print("=" * 70)
