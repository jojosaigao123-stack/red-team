"""
专业OS检测 - 使用Nmap OS指纹识别
"""
import subprocess
import re
import json

HTB_IP = "10.129.100.29"

print("=" * 70)
print("专业OS检测 - Nmap OS指纹识别")
print("=" * 70)

# 方法1: Nmap OS检测（最专业）
print("\n[方法1] Nmap OS指纹识别 (需要管理员权限)")
print("-" * 70)
try:
    # -O: OS检测
    # --osscan-guess: 激进猜测
    # -Pn: 跳过主机发现
    # --max-os-tries 1: 最多尝试1次（加快速度）
    result = subprocess.run(
        ['nmap', '-O', '--osscan-guess', '-Pn', '--max-os-tries', '1', HTB_IP],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    output = result.stdout
    print(output)
    
    # 提取关键信息
    os_match = re.search(r'OS details: (.+)', output)
    running_match = re.search(r'Running: (.+)', output)
    cpe_match = re.search(r'OS CPE: (.+)', output)
    
    if os_match or running_match:
        print("\n" + "=" * 70)
        print("✅ OS检测结果")
        print("=" * 70)
        if os_match:
            print(f"详细信息: {os_match.group(1)}")
        if running_match:
            print(f"运行系统: {running_match.group(1)}")
        if cpe_match:
            print(f"CPE标识: {cpe_match.group(1)}")
    else:
        print("\n⚠️  Nmap未能确定OS（可能需要管理员权限）")
        
except FileNotFoundError:
    print("❌ Nmap未安装")
    print("   安装: https://nmap.org/download.html")
except subprocess.TimeoutExpired:
    print("❌ Nmap超时")
except Exception as e:
    print(f"❌ 错误: {e}")

# 方法2: Nmap服务版本检测（更准确）
print("\n[方法2] Nmap服务版本检测")
print("-" * 70)
try:
    result = subprocess.run(
        ['nmap', '-sV', '--version-intensity', '5', '-p21,22,23,80', HTB_IP],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    output = result.stdout
    print(output)
    
    # 从服务版本推断OS
    if 'vsftpd' in output.lower():
        print("\n✅ 从服务推断: Linux (vsftpd)")
    if 'openssh' in output.lower():
        # 提取OpenSSH版本
        ssh_match = re.search(r'OpenSSH[\s_]+([\d.]+[^\s]*)', output, re.IGNORECASE)
        if ssh_match:
            ssh_version = ssh_match.group(1)
            print(f"✅ 从服务推断: Linux/Unix (OpenSSH {ssh_version})")
    
except Exception as e:
    print(f"❌ 错误: {e}")

# 方法3: p0f被动指纹识别（如果有流量）
print("\n[方法3] TCP/IP栈指纹分析")
print("-" * 70)
try:
    # 使用nmap的TCP/IP指纹
    result = subprocess.run(
        ['nmap', '-O', '--osscan-limit', '-Pn', HTB_IP],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    # 查找TCP序列号预测
    seq_match = re.search(r'TCP Sequence Prediction: (.+)', result.stdout)
    if seq_match:
        print(f"TCP序列号预测: {seq_match.group(1)}")
    
    # IP ID序列生成
    ipid_match = re.search(r'IP ID Sequence Generation: (.+)', result.stdout)
    if ipid_match:
        print(f"IP ID序列生成: {ipid_match.group(1)}")
        
except Exception as e:
    print(f"⚠️  {e}")

# 方法4: 综合多个指标
print("\n[方法4] 综合分析")
print("-" * 70)

indicators = {
    'os_type': None,
    'confidence': 0,
    'evidence': []
}

# TTL分析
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
        if ttl <= 64:
            indicators['os_type'] = 'Linux/Unix'
            indicators['confidence'] += 30
            indicators['evidence'].append(f'TTL={ttl} (Linux范围)')
        elif ttl <= 128:
            indicators['os_type'] = 'Windows'
            indicators['confidence'] += 30
            indicators['evidence'].append(f'TTL={ttl} (Windows范围)')
except:
    pass

# FTP Banner分析
try:
    from ftplib import FTP
    ftp = FTP(timeout=3)
    ftp.connect(HTB_IP, 21)
    banner = ftp.getwelcome()
    
    if 'vsftpd' in banner.lower():
        indicators['os_type'] = 'Linux'
        indicators['confidence'] += 50
        indicators['evidence'].append('vsftpd (Linux专用)')
    elif 'proftpd' in banner.lower():
        indicators['os_type'] = 'Linux/Unix'
        indicators['confidence'] += 40
        indicators['evidence'].append('ProFTPD')
    elif 'microsoft' in banner.lower():
        indicators['os_type'] = 'Windows'
        indicators['confidence'] += 50
        indicators['evidence'].append('Microsoft FTP')
    
    ftp.quit()
except:
    pass

# 端口指纹
open_ports = []
for port in [22, 23, 135, 139, 445, 3389]:
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        if sock.connect_ex((HTB_IP, port)) == 0:
            open_ports.append(port)
        sock.close()
    except:
        pass

if 22 in open_ports:
    if indicators['os_type'] != 'Windows':
        indicators['confidence'] += 20
        indicators['evidence'].append('SSH端口开放 (常见于Linux)')
if 3389 in open_ports or 445 in open_ports:
    indicators['os_type'] = 'Windows'
    indicators['confidence'] += 40
    indicators['evidence'].append('Windows特征端口开放')

# 输出结果
print("\n" + "=" * 70)
print("综合分析结果")
print("=" * 70)
print(f"操作系统: {indicators['os_type']}")
print(f"置信度: {indicators['confidence']}%")
print(f"\n证据:")
for evidence in indicators['evidence']:
    print(f"  • {evidence}")

# 最终结论
print("\n" + "=" * 70)
print("最终结论")
print("=" * 70)
if indicators['confidence'] >= 70:
    print(f"✅ 高置信度: {indicators['os_type']}")
elif indicators['confidence'] >= 40:
    print(f"⚠️  中等置信度: {indicators['os_type']}")
else:
    print(f"❌ 低置信度，需要更多信息")

print("=" * 70)
