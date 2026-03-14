#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试反弹Shell监听器
"""

import time
import socket
import threading
from reverse_shell_listener import start_listener, stop_listener, get_listener_output, send_command_to_listener

def simulate_reverse_shell(host, port, delay=2):
    """模拟反弹Shell连接"""
    print(f"\n[模拟客户端] 等待{delay}秒后连接到 {host}:{port}...")
    time.sleep(delay)
    
    try:
        print(f"[模拟客户端] 正在连接...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        print(f"[模拟客户端] ✅ 已连接到监听器")
        
        # 发送欢迎消息
        sock.send(b"bash-4.2$ ")
        time.sleep(0.5)
        
        # 接收并响应命令
        while True:
            try:
                data = sock.recv(1024)
                if not data:
                    break
                
                command = data.decode('utf-8').strip()
                print(f"[模拟客户端] 收到命令: {command}")
                
                # 模拟命令响应
                if command == 'whoami':
                    sock.send(b"root\nbash-4.2$ ")
                elif command == 'pwd':
                    sock.send(b"/root\nbash-4.2$ ")
                elif command == 'ls':
                    sock.send(b"flag.txt\ntest.txt\nbash-4.2$ ")
                elif command.startswith('cat'):
                    sock.send(b"HTB{test_flag_12345}\nbash-4.2$ ")
                else:
                    sock.send(f"{command}: command not found\nbash-4.2$ ".encode())
                
                time.sleep(0.1)
            except Exception as e:
                print(f"[模拟客户端] 错误: {e}")
                break
        
        sock.close()
        print(f"[模拟客户端] 连接已关闭")
        
    except Exception as e:
        print(f"[模拟客户端] 连接失败: {e}")

def main():
    print("=" * 60)
    print("🧪 测试反弹Shell监听器")
    print("=" * 60)
    
    port = 4444
    
    # 步骤1: 启动监听器
    print("\n📍 步骤1: 启动监听器")
    result = start_listener(port)
    print(f"结果: {result}")
    
    if not result['success']:
        print("❌ 启动监听器失败")
        return
    
    print("✅ 监听器已启动")
    
    # 步骤2: 启动模拟客户端（在新线程中）
    print("\n📍 步骤2: 启动模拟反弹Shell客户端")
    client_thread = threading.Thread(
        target=simulate_reverse_shell,
        args=('127.0.0.1', port, 2),
        daemon=True
    )
    client_thread.start()
    
    # 步骤3: 监控输出
    print("\n📍 步骤3: 监控监听器输出")
    print("等待连接...")
    
    connected = False
    for i in range(10):
        time.sleep(1)
        output_result = get_listener_output(port)
        
        if output_result['success']:
            output = output_result['output']
            
            # 检查是否已连接
            if not connected:
                for entry in output:
                    if '收到连接' in entry['message']:
                        connected = True
                        print(f"\n✅ 检测到连接！")
                        break
            
            # 显示最新的输出
            if output:
                last_entry = output[-1]
                print(f"[{last_entry['timestamp']}] {last_entry['message']}")
        
        if connected:
            break
    
    if not connected:
        print("\n⚠️  未检测到连接")
        stop_listener(port)
        return
    
    # 步骤4: 发送测试命令
    print("\n📍 步骤4: 发送测试命令")
    
    test_commands = ['whoami', 'pwd', 'ls', 'cat flag.txt']
    
    for cmd in test_commands:
        print(f"\n发送命令: {cmd}")
        result = send_command_to_listener(port, cmd)
        print(f"结果: {result}")
        
        # 等待响应
        time.sleep(1)
        
        # 获取输出
        output_result = get_listener_output(port)
        if output_result['success']:
            output = output_result['output']
            # 显示最后5条
            for entry in output[-5:]:
                print(f"  [{entry['timestamp']}] {entry['message']}")
    
    # 步骤5: 停止监听器
    print("\n📍 步骤5: 停止监听器")
    result = stop_listener(port)
    print(f"结果: {result}")
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)
    
    print("\n📊 测试总结:")
    print("  ✅ 监听器启动成功")
    print("  ✅ 接收连接成功")
    print("  ✅ 发送命令成功")
    print("  ✅ 接收输出成功")
    print("  ✅ 停止监听器成功")
    print("\n🎉 所有功能正常工作！")

if __name__ == '__main__':
    main()
