#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Telnet调试 - 显示所有原始数据
"""

import socket
import time

def debug_telnet(host, port):
    """调试Telnet连接，显示所有原始数据"""
    print(f"[*] 连接到 {host}:{port}...")
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(10)
    
    try:
        s.connect((host, port))
        print("[+] 连接成功!\n")
    except Exception as e:
        print(f"[-] 连接失败: {e}")
        return
    
    # 非阻塞模式
    s.setblocking(False)
    
    print("=" * 60)
    print("接收初始数据 (10秒)...")
    print("=" * 60)
    
    all_data = b''
    for i in range(20):
        try:
            chunk = s.recv(4096)
            if chunk:
                all_data += chunk
                print(f"\n[{i}] 接收 {len(chunk)} 字节:")
                print(f"HEX: {chunk.hex()}")
                print(f"ASCII: {chunk.decode('utf-8', errors='ignore')}")
                print(f"REPR: {repr(chunk)}")
        except BlockingIOError:
            pass
        time.sleep(0.5)
    
    if not all_data:
        print("\n[-] 未接收到任何数据!")
        print("\n可能的原因:")
        print("1. HTB机器未启动或已重置")
        print("2. 端口23不是Telnet服务")
        print("3. 服务配置问题")
        print("\n建议:")
        print("1. 访问 https://app.hackthebox.com")
        print("2. 检查Meow机器状态")
        print("3. 如果是'Inactive'，点击'Spawn Machine'")
        print("4. 等待1-2分钟后重试")
    else:
        print(f"\n[+] 总共接收 {len(all_data)} 字节")
        
        # 分析数据
        print("\n" + "=" * 60)
        print("数据分析:")
        print("=" * 60)
        
        # 检查Telnet IAC命令
        if b'\xff' in all_data:
            print("[+] 检测到Telnet IAC命令 (0xFF)")
            iac_count = all_data.count(b'\xff')
            print(f"    IAC命令数量: {iac_count}")
        else:
            print("[-] 未检测到Telnet IAC命令")
        
        # 检查常见提示符
        text = all_data.decode('utf-8', errors='ignore')
        prompts = ['login:', 'Login:', 'username:', 'Username:', 'Password:', 'password:']
        found_prompts = [p for p in prompts if p in text]
        
        if found_prompts:
            print(f"[+] 检测到提示符: {found_prompts}")
        else:
            print("[-] 未检测到常见登录提示符")
        
        # 尝试发送用户名
        print("\n" + "=" * 60)
        print("尝试发送用户名 'root'...")
        print("=" * 60)
        
        s.send(b'root\r\n')
        time.sleep(2)
        
        response = b''
        for i in range(10):
            try:
                chunk = s.recv(4096)
                if chunk:
                    response += chunk
                    print(f"\n接收响应 {len(chunk)} 字节:")
                    print(f"HEX: {chunk.hex()}")
                    print(f"ASCII: {chunk.decode('utf-8', errors='ignore')}")
            except BlockingIOError:
                pass
            time.sleep(0.3)
        
        if response:
            print(f"\n[+] 收到响应 {len(response)} 字节")
        else:
            print("\n[-] 未收到响应")
    
    s.close()
    print("\n[*] 连接关闭")

if __name__ == "__main__":
    debug_telnet("10.129.98.72", 23)
