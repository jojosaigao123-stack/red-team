"""
简单的FTP版本获取
"""

import socket

def get_ftp_version(host, port=21, timeout=5):
    """获取FTP版本"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        
        # 接收banner
        banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
        sock.close()
        
        print(f"FTP Banner: {banner}")
        
        # 提取版本
        if 'vsFTPd' in banner or 'vsftpd' in banner:
            import re
            match = re.search(r'(\d+\.\d+\.\d+)', banner)
            if match:
                version = f"vsftpd {match.group(1)}"
                print(f"版本: {version}")
                return version
        
        return banner
        
    except Exception as e:
        print(f"错误: {e}")
        return None

if __name__ == "__main__":
    host = "10.129.100.28"
    print(f"正在获取 {host}:21 的FTP版本...")
    get_ftp_version(host)
