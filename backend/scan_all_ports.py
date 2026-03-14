"""
扫描所有常见端口，找到可以登录的服务
"""
import socket

HTB_IP = "10.129.100.29"

print("=" * 70)
print(f"扫描 {HTB_IP} 的所有常见端口")
print("=" * 70)

# 常见端口
ports = {
    21: 'FTP',
    22: 'SSH',
    23: 'Telnet',
    25: 'SMTP',
    80: 'HTTP',
    110: 'POP3',
    143: 'IMAP',
    443: 'HTTPS',
    445: 'SMB',
    3306: 'MySQL',
    3389: 'RDP',
    5432: 'PostgreSQL',
    5900: 'VNC',
    8080: 'HTTP-Alt',
}

open_ports = []

print("\n扫描中...")
for port, service in sorted(ports.items()):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((HTB_IP, port))
        sock.close()
        
        if result == 0:
            open_ports.append((port, service))
            print(f"✅ {port:5d} - {service}")
    except:
        pass

print("\n" + "=" * 70)
print(f"发现 {len(open_ports)} 个开放端口")
print("=" * 70)

if open_ports:
    print("\n可以尝试的攻击向量:")
    for port, service in open_ports:
        if port == 21:
            print(f"  • FTP ({port}): 已知可以匿名登录")
        elif port == 22:
            print(f"  • SSH ({port}): 需要密钥或密码，可以尝试弱密码")
        elif port == 23:
            print(f"  • Telnet ({port}): 可以尝试root空密码登录")
        elif port == 3306:
            print(f"  • MySQL ({port}): 可以尝试root空密码")
        elif port == 5432:
            print(f"  • PostgreSQL ({port}): 可以尝试postgres空密码")
        else:
            print(f"  • {service} ({port})")

print("\n" + "=" * 70)
