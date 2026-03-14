"""
检测HTB靶机的操作系统类型
"""
import socket
import subprocess
import re

HTB_IP = "10.129.100.29"

print("=" * 70)
print(f"检测操作系统: {HTB_IP}")
print("=" * 70)

# 方法1: TTL值判断
print("\n[方法1] 通过TTL值判断")
print("-" * 70)
try:
    result = subprocess.run(
        ['ping', '-n', '1', HTB_IP],
        capture_output=True,
        text=True,
        timeout=5
    )
    
    output = result.stdout
    print(f"Ping输出:\n{output}")
    
    # 提取TTL值
    ttl_match = re.search(r'TTL=(\d+)', output, re.IGNORECASE)
    if ttl_match:
        ttl = int(ttl_match.group(1))
        print(f"\n✅ TTL值: {ttl}")
        
        # TTL判断规则
        if ttl <= 64:
            os_guess = "Linux/Unix"
            print(f"📌 操作系统: {os_guess} (TTL ≤ 64)")
        elif ttl <= 128:
            os_guess = "Windows"
            print(f"📌 操作系统: {os_guess} (64 < TTL ≤ 128)")
        else:
            os_guess = "Network Device/Other"
            print(f"📌 操作系统: {os_guess} (TTL > 128)")
    else:
        print("⚠️  无法提取TTL值")
        
except Exception as e:
    print(f"❌ Ping失败: {e}")

# 方法2: Nmap OS检测
print("\n[方法2] 使用Nmap OS检测")
print("-" * 70)
try:
    result = subprocess.run(
        ['nmap', '-O', '--osscan-guess', HTB_IP],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    output = result.stdout
    
    # 提取OS信息
    os_lines = []
    in_os_section = False
    for line in output.split('\n'):
        if 'OS details:' in line or 'Running:' in line or 'OS CPE:' in line:
            os_lines.append(line)
            in_os_section = True
        elif in_os_section and line.strip() and not line.startswith('Network'):
            os_lines.append(line)
        elif in_os_section and not line.strip():
            break
    
    if os_lines:
        print("✅ Nmap OS检测结果:")
        for line in os_lines:
            print(f"   {line}")
    else:
        print("⚠️  Nmap未能检测到OS信息")
        print(f"   完整输出:\n{output}")
        
except FileNotFoundError:
    print("⚠️  Nmap未安装")
except Exception as e:
    print(f"❌ Nmap检测失败: {e}")

# 方法3: FTP Banner分析
print("\n[方法3] 通过FTP Banner分析")
print("-" * 70)
try:
    from ftplib import FTP
    
    ftp = FTP(timeout=5)
    ftp.connect(HTB_IP, 21)
    banner = ftp.getwelcome()
    
    print(f"FTP Banner: {banner}")
    
    # vsftpd通常是Linux
    if 'vsftpd' in banner.lower():
        print(f"📌 操作系统: Linux (vsftpd是Linux专用FTP服务器)")
    elif 'proftpd' in banner.lower():
        print(f"📌 操作系统: Linux/Unix (ProFTPD)")
    elif 'microsoft' in banner.lower():
        print(f"📌 操作系统: Windows (Microsoft FTP)")
    elif 'filezilla' in banner.lower():
        print(f"📌 操作系统: Windows/Linux (FileZilla跨平台)")
    else:
        print(f"⚠️  无法从banner判断OS")
    
    ftp.quit()
    
except Exception as e:
    print(f"❌ FTP连接失败: {e}")

# 方法4: 端口指纹
print("\n[方法4] 通过开放端口推断")
print("-" * 70)
common_ports = {
    21: "FTP",
    22: "SSH", 
    23: "Telnet",
    80: "HTTP",
    443: "HTTPS",
    3389: "RDP (Windows)",
    445: "SMB (Windows)",
    139: "NetBIOS (Windows)",
}

open_ports = []
for port, service in common_ports.items():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((HTB_IP, port))
        sock.close()
        if result == 0:
            open_ports.append((port, service))
            print(f"✅ 端口 {port} 开放 - {service}")
    except:
        pass

if open_ports:
    # 判断逻辑
    port_nums = [p[0] for p in open_ports]
    
    if 3389 in port_nums or 445 in port_nums or 139 in port_nums:
        print(f"\n📌 操作系统: Windows (检测到Windows特征端口)")
    elif 22 in port_nums:
        print(f"\n📌 操作系统: Linux/Unix (检测到SSH)")
    else:
        print(f"\n⚠️  无法从端口明确判断")

# 总结
print("\n" + "=" * 70)
print("检测总结")
print("=" * 70)
