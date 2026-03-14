#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
搭建一个简单的漏洞测试服务器
用于测试exploit是否真的可以用
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import os
import subprocess
import urllib.parse


class VulnerableHTTPHandler(BaseHTTPRequestHandler):
    """
    模拟存在漏洞的HTTP服务器
    用于测试exploit
    """
    
    def do_GET(self):
        """处理GET请求"""
        
        # 模拟Apache CVE-2021-41773 路径遍历漏洞
        if '.%2e' in self.path or '%%32%65' in self.path:
            print(f"[VULN] 检测到路径遍历尝试: {self.path}")
            
            # 解码路径
            decoded_path = urllib.parse.unquote(self.path)
            decoded_path = decoded_path.replace('.%2e', '..')
            decoded_path = decoded_path.replace('%%32%65', '..')
            
            # 提取文件路径
            if '/etc/passwd' in decoded_path:
                print("[VULN] 尝试读取/etc/passwd")
                
                # 返回模拟的/etc/passwd内容
                self.send_response(200)
                self.send_header('Content-type', 'text/plain')
                self.end_headers()
                
                passwd_content = """root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
sys:x:3:3:sys:/dev:/usr/sbin/nologin
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
mysql:x:999:999::/home/mysql:/bin/sh
"""
                self.wfile.write(passwd_content.encode())
                print("[SUCCESS] 成功利用路径遍历漏洞！")
                return
        
        # 模拟Shellshock漏洞
        user_agent = self.headers.get('User-Agent', '')
        if '() {' in user_agent and '/bin/bash' in user_agent:
            print(f"[VULN] 检测到Shellshock尝试: {user_agent}")
            
            # 提取命令
            if '-c' in user_agent:
                try:
                    cmd_start = user_agent.index('-c') + 4
                    cmd_end = user_agent.index('"', cmd_start)
                    command = user_agent[cmd_start:cmd_end].strip()
                    
                    print(f"[VULN] 尝试执行命令: {command}")
                    
                    # 执行命令（安全版本，只允许特定命令）
                    if command in ['id', 'whoami', 'pwd']:
                        self.send_response(200)
                        self.send_header('Content-type', 'text/plain')
                        self.end_headers()
                        
                        # 模拟命令输出
                        if command == 'id':
                            output = "uid=33(www-data) gid=33(www-data) groups=33(www-data)\n"
                        elif command == 'whoami':
                            output = "www-data\n"
                        elif command == 'pwd':
                            output = "/var/www/html\n"
                        
                        self.wfile.write(output.encode())
                        print(f"[SUCCESS] 成功利用Shellshock漏洞！执行了命令: {command}")
                        return
                except:
                    pass
        
        # 默认响应
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        html = """
        <html>
        <head><title>Vulnerable Test Server</title></head>
        <body>
        <h1>漏洞测试服务器</h1>
        <p>这是一个用于测试exploit的服务器</p>
        <p>存在以下漏洞:</p>
        <ul>
            <li>CVE-2021-41773 - Apache 路径遍历</li>
            <li>CVE-2014-6271 - Shellshock</li>
        </ul>
        </body>
        </html>
        """
        self.wfile.write(html.encode())
    
    def do_POST(self):
        """处理POST请求"""
        
        # 模拟Apache RCE
        if '/cgi-bin/' in self.path and '.%2e' in self.path:
            print(f"[VULN] 检测到Apache RCE尝试: {self.path}")
            
            # 读取POST数据
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8', errors='ignore')
            
            print(f"[VULN] POST数据: {post_data}")
            
            # 检查是否包含命令
            if 'echo' in post_data or 'id' in post_data:
                self.send_response(200)
                self.send_header('Content-type', 'text/plain')
                self.end_headers()
                
                # 模拟命令执行结果
                output = "uid=33(www-data) gid=33(www-data) groups=33(www-data)\n"
                self.wfile.write(output.encode())
                print("[SUCCESS] 成功利用Apache RCE漏洞！")
                return
        
        # 默认响应
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"OK")
    
    def log_message(self, format, *args):
        """自定义日志"""
        print(f"[HTTP] {format % args}")


def start_vulnerable_server(port=8888):
    """启动漏洞测试服务器"""
    
    print("=" * 60)
    print("🔥 启动漏洞测试服务器")
    print("=" * 60)
    print()
    print(f"📍 地址: http://localhost:{port}")
    print(f"📍 用途: 测试exploit是否真的可以用")
    print()
    print("⚠️  这个服务器故意包含漏洞，仅用于测试！")
    print()
    print("存在的漏洞:")
    print("  - CVE-2021-41773 (Apache 路径遍历)")
    print("  - CVE-2014-6271 (Shellshock)")
    print()
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    print()
    
    server = HTTPServer(('localhost', port), VulnerableHTTPHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
        server.shutdown()


if __name__ == "__main__":
    start_vulnerable_server()
