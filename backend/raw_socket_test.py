#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
原始socket测试 - 完全不处理协议，只看原始数据
"""

import socket
import time
import select

def raw_test(host, port):
    """最原始的socket测试"""
    print(f"[*] 测试 {host}:{port}")
    print("=" * 60)
    
    # 创建socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(5)
    
    try:
        # 连接
        print("[*] 正在连接...")
        start = time.time()
        sock.connect((host, port))
        elapsed = time.time() - start
        print(f"[+] 连接成功! 耗时: {elapsed:.3f}秒")
        
        # 使用select等待数据
        print("\n[*] 使用select等待数据 (10秒)...")
        sock.setblocking(False)
        
        all_data = b''
        timeout = 10
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # 使用select检查是否有数据可读
            ready = select.select([sock], [], [], 0.5)
            
            if ready[0]:
                try:
                    data = sock.recv(4096)
                    if data:
                        all_data += data
                        print(f"\n[+] 接收到 {len(data)} 字节:")
                        print(f"    HEX: {data.hex()[:100]}...")
                        print(f"    ASCII: {repr(data[:100])}")
                        
                        # 立即尝试再读
                        time.sleep(0.1)
                    else:
                        print("[-] 连接关闭")
                        break
                except Exception as e:
                    print(f"[-] 读取错误: {e}")
                    break
            else:
                # 没有数据，继续等待
                pass
        
        print(f"\n[*] 等待结束，总共接收: {len(all_data)} 字节")
        
        if all_data:
            print("\n" + "=" * 60)
            print("完整数据分析:")
            print("=" * 60)
            print(f"总长度: {len(all_data)} 字节")
            print(f"\n完整HEX:\n{all_data.hex()}")
            print(f"\n完整ASCII:\n{all_data.decode('utf-8', errors='ignore')}")
            print(f"\n完整REPR:\n{repr(all_data)}")
            
            # 检查是否是Telnet
            if b'\xff' in all_data:
                print("\n[+] 这是Telnet协议! (包含IAC 0xFF)")
            else:
                print("\n[?] 不包含Telnet IAC命令")
            
            return True
        else:
            print("\n[-] 没有接收到任何数据!")
            print("\n可能的原因:")
            print("1. 服务器等待客户端先发送数据")
            print("2. 服务器需要特定的握手")
            print("3. 服务器没有运行")
            
            # 尝试主动发送数据
            print("\n[*] 尝试主动发送数据...")
            test_strings = [
                b'\r\n',
                b'hello\r\n',
                b'\xff\xfb\x01',  # IAC WILL ECHO
                b'GET / HTTP/1.0\r\n\r\n',
            ]
            
            for test in test_strings:
                print(f"\n[*] 发送: {repr(test)}")
                sock.send(test)
                time.sleep(1)
                
                # 尝试读取响应
                try:
                    response = sock.recv(4096)
                    if response:
                        print(f"[+] 收到响应: {len(response)} 字节")
                        print(f"    HEX: {response.hex()[:100]}")
                        print(f"    ASCII: {repr(response[:100])}")
                        return True
                except:
                    print("[-] 无响应")
            
            return False
            
    except socket.timeout:
        print("[-] 连接超时")
        return False
    except Exception as e:
        print(f"[-] 错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        sock.close()
        print("\n[*] 连接已关闭")

if __name__ == "__main__":
    raw_test("10.129.98.72", 23)
