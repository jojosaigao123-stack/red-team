"""
高级OS指纹识别 - 纯Python实现
基于多种技术：TCP/IP栈分析、服务指纹、行为特征
"""
import socket
import struct
import subprocess
import re
from ftplib import FTP
import time

HTB_IP = "10.129.100.29"

print("=" * 70)
print("高级OS指纹识别")
print("=" * 70)

results = {
    'os_type': 'Unknown',
    'os_version': None,
    'confidence': 0,
    'evidence': [],
    'kernel_version': None,
    'distribution': None
}

# 1. TTL分析（基础但可靠）
print("\n[1] TTL指纹分析")
print("-" * 70)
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
        
        # 精确的TTL判断
        if ttl == 64 or ttl == 63:
            results['os_type'] = 'Linux'
            results['confidence'] += 25
            results['evidence'].append(f'TTL={ttl} (Linux默认64)')
        elif ttl == 255 or ttl == 254:
            results['os_type'] = 'Cisco/Network Device'
            results['confidence'] += 30
            results['evidence'].append(f'TTL={ttl} (网络设备)')
        elif ttl == 128 or ttl == 127:
            results['os_type'] = 'Windows'
            results['confidence'] += 25
            results['evidence'].append(f'TTL={ttl} (Windows默认128)')
        elif ttl <= 64:
            results['os_type'] = 'Linux/Unix'
            results['confidence'] += 20
            results['evidence'].append(f'TTL={ttl} (Unix-like)')
            
except Exception as e:
    print(f"⚠️  TTL检测失败: {e}")

# 2. FTP Banner深度分析
print("\n[2] FTP服务指纹分析")
print("-" * 70)
try:
    ftp = FTP(timeout=5)
    ftp.connect(HTB_IP, 21)
    banner = ftp.getwelcome()
    
    print(f"Banner: {banner}")
    
    # vsftpd - Linux专用
    if 'vsftpd' in banner.lower():
        version_match = re.search(r'vsftpd[\s]+(\d+\.\d+\.\d+)', banner, re.IGNORECASE)
        if version_match:
            version = version_match.group(1)
            results['os_version'] = f'vsftpd {version}'
            
            # vsftpd版本对应的Linux发行版
            if version.startswith('3.0'):
                results['distribution'] = 'Ubuntu 18.04+ / Debian 10+ / CentOS 8+'
                results['confidence'] += 30
            elif version.startswith('2.3'):
                results['distribution'] = 'Ubuntu 14.04 / Debian 8 / CentOS 7'
                results['confidence'] += 30
        
        results['os_type'] = 'Linux'
        results['confidence'] += 40
        results['evidence'].append('vsftpd (Linux专用FTP服务器)')
    
    # ProFTPD
    elif 'proftpd' in banner.lower():
        results['os_type'] = 'Linux/Unix'
        results['confidence'] += 35
        results['evidence'].append('ProFTPD (Unix-like)')
    
    # Microsoft FTP
    elif 'microsoft' in banner.lower():
        results['os_type'] = 'Windows'
        results['confidence'] += 40
        results['evidence'].append('Microsoft FTP Service')
        
        # 提取Windows版本
        if 'Version 7.5' in banner:
            results['os_version'] = 'Windows Server 2008 R2 / Windows 7'
        elif 'Version 8.5' in banner:
            results['os_version'] = 'Windows Server 2012'
        elif 'Version 10.0' in banner:
            results['os_version'] = 'Windows Server 2016+'
    
    # Pure-FTPd
    elif 'pure-ftpd' in banner.lower():
        results['os_type'] = 'Linux/Unix'
        results['confidence'] += 30
        results['evidence'].append('Pure-FTPd')
    
    ftp.quit()
    
except Exception as e:
    print(f"⚠️  FTP分析失败: {e}")

# 3. SSH Banner分析（如果端口22开放）
print("\n[3] SSH服务指纹分析")
print("-" * 70)
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    sock.connect((HTB_IP, 22))
    
    # 接收SSH banner
    banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
    print(f"SSH Banner: {banner}")
    
    if 'OpenSSH' in banner:
        # 提取OpenSSH版本
        version_match = re.search(r'OpenSSH[_\s]+([\d.]+[^\s]*)', banner)
        if version_match:
            ssh_version = version_match.group(1)
            print(f"OpenSSH版本: {ssh_version}")
            
            # OpenSSH版本对应的OS
            if 'Ubuntu' in banner:
                results['distribution'] = 'Ubuntu'
                results['confidence'] += 20
                results['evidence'].append(f'OpenSSH {ssh_version} (Ubuntu)')
            elif 'Debian' in banner:
                results['distribution'] = 'Debian'
                results['confidence'] += 20
                results['evidence'].append(f'OpenSSH {ssh_version} (Debian)')
            else:
                results['evidence'].append(f'OpenSSH {ssh_version}')
            
            results['os_type'] = 'Linux'
            results['confidence'] += 25
    
    sock.close()
    
except socket.timeout:
    print("端口22未开放或超时")
except ConnectionRefusedError:
    print("端口22连接被拒绝")
except Exception as e:
    print(f"⚠️  SSH分析失败: {e}")

# 4. Telnet Banner分析（如果端口23开放）
print("\n[4] Telnet服务指纹分析")
print("-" * 70)
try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    sock.connect((HTB_IP, 23))
    
    # 接收Telnet banner
    time.sleep(0.5)
    banner = sock.recv(4096).decode('utf-8', errors='ignore')
    
    if banner:
        print(f"Telnet Banner (前200字符):\n{banner[:200]}")
        
        # 分析banner内容
        if 'ubuntu' in banner.lower():
            results['distribution'] = 'Ubuntu'
            results['confidence'] += 25
            results['evidence'].append('Telnet banner显示Ubuntu')
        elif 'debian' in banner.lower():
            results['distribution'] = 'Debian'
            results['confidence'] += 25
            results['evidence'].append('Telnet banner显示Debian')
        elif 'centos' in banner.lower() or 'red hat' in banner.lower():
            results['distribution'] = 'CentOS/RHEL'
            results['confidence'] += 25
            results['evidence'].append('Telnet banner显示CentOS/RHEL')
        elif 'windows' in banner.lower():
            results['os_type'] = 'Windows'
            results['confidence'] += 30
            results['evidence'].append('Telnet banner显示Windows')
    
    sock.close()
    
except:
    print("端口23未开放或无法连接")

# 5. 端口组合分析
print("\n[5] 端口组合指纹分析")
print("-" * 70)

common_ports = {
    22: 'SSH',
    23: 'Telnet',
    80: 'HTTP',
    135: 'MSRPC (Windows)',
    139: 'NetBIOS (Windows)',
    443: 'HTTPS',
    445: 'SMB (Windows)',
    3389: 'RDP (Windows)',
}

open_ports = []
for port, service in common_ports.items():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        if sock.connect_ex((HTB_IP, port)) == 0:
            open_ports.append((port, service))
            print(f"✅ {port} - {service}")
        sock.close()
    except:
        pass

# 根据端口组合判断
port_nums = [p[0] for p in open_ports]

if 135 in port_nums or 139 in port_nums or 445 in port_nums or 3389 in port_nums:
    results['os_type'] = 'Windows'
    results['confidence'] += 35
    results['evidence'].append('检测到Windows特征端口')
elif 22 in port_nums and results['os_type'] != 'Windows':
    if results['os_type'] == 'Unknown':
        results['os_type'] = 'Linux/Unix'
    results['confidence'] += 15
    results['evidence'].append('SSH端口开放 (Unix-like特征)')

# 最终结果
print("\n" + "=" * 70)
print("OS指纹识别结果")
print("=" * 70)
print(f"操作系统类型: {results['os_type']}")
if results['distribution']:
    print(f"发行版: {results['distribution']}")
if results['os_version']:
    print(f"版本信息: {results['os_version']}")
print(f"置信度: {results['confidence']}%")

print(f"\n证据链:")
for i, evidence in enumerate(results['evidence'], 1):
    print(f"  {i}. {evidence}")

print("\n" + "=" * 70)
if results['confidence'] >= 80:
    print(f"✅ 高置信度识别: {results['os_type']}")
    if results['distribution']:
        print(f"   发行版: {results['distribution']}")
elif results['confidence'] >= 50:
    print(f"⚠️  中等置信度: {results['os_type']}")
else:
    print(f"❌ 低置信度，建议使用Nmap -O进行深度检测")

print("=" * 70)
