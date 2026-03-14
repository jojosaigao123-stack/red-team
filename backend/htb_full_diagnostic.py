#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTB Meow 完整诊断工具
"""

import socket
import subprocess
import platform
import time
import sys

def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def check_ping(target):
    """检查ping连通性"""
    print_section("1. 检查网络连通性")
    
    try:
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        cmd = ['ping', param, '4', target]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=15
        )
        
        print(result.stdout)
        
        if result.returncode == 0:
            print("✅ Ping成功 - 主机可达")
            return True
        else:
            print("❌ Ping失败 - 主机不可达")
            return False
            
    except Exception as e:
        print(f"❌ Ping测试失败: {e}")
        return False

def check_port(target, port):
    """检查端口连通性"""
    print_section(f"2. 检查端口 {port}")
    
    try:
        print(f"[*] 尝试连接 {target}:{port}...")
        
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        
        start_time = time.time()
        result = s.connect_ex((target, port))
        elapsed = time.time() - start_time
        
        s.close()
        
        if result == 0:
            print(f"✅ 端口 {port} 开放 (连接耗时: {elapsed:.2f}秒)")
            return True
        else:
            print(f"❌ 端口 {port} 关闭或不可达 (错误代码: {result})")
            return False
            
    except socket.timeout:
        print(f"❌ 连接超时 (>{s.gettimeout()}秒)")
        return False
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

def test_telnet_connection(target, port):
    """测试Telnet连接"""
    print_section("3. 测试Telnet协议")
    
    try:
        print(f"[*] 建立TCP连接...")
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(10)
        s.connect((target, port))
        print("✅ TCP连接成功")
        
        print("[*] 等待服务器响应...")
        s.setblocking(False)
        
        # 尝试多次接收
        data = b''
        for i in range(5):
            try:
                chunk = s.recv(4096)
                if chunk:
                    data += chunk
                    print(f"  接收到 {len(chunk)} 字节")
            except BlockingIOError:
                pass
            time.sleep(0.5)
        
        s.close()
        
        if data:
            print(f"\n✅ 接收到数据 (总计 {len(data)} 字节)")
            print(f"\nHex: {data[:100].hex()}")
            print(f"\nASCII: {data.decode('utf-8', errors='ignore')[:200]}")
            
            # 检查Telnet特征
            if b'\xff' in data:
                print("\n✅ 检测到Telnet IAC命令 (0xFF)")
                return True
            else:
                print("\n⚠️  未检测到Telnet IAC命令")
                return True
        else:
            print("\n❌ 未接收到任何数据")
            print("   可能原因:")
            print("   - 服务器未响应")
            print("   - 防火墙阻止")
            print("   - 服务未运行")
            return False
            
    except socket.timeout:
        print("❌ 连接超时")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def check_openvpn():
    """检查OpenVPN状态"""
    print_section("4. 检查OpenVPN状态")
    
    try:
        if platform.system().lower() == 'windows':
            result = subprocess.run(
                ['tasklist'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if 'openvpn' in result.stdout.lower():
                print("✅ OpenVPN进程正在运行")
                
                # 显示相关进程
                for line in result.stdout.split('\n'):
                    if 'openvpn' in line.lower():
                        print(f"   {line.strip()}")
                return True
            else:
                print("❌ 未找到OpenVPN进程")
                print("   请确保OpenVPN正在运行")
                return False
        else:
            result = subprocess.run(
                ['ps', 'aux'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if 'openvpn' in result.stdout.lower():
                print("✅ OpenVPN进程正在运行")
                return True
            else:
                print("❌ 未找到OpenVPN进程")
                return False
                
    except Exception as e:
        print(f"⚠️  无法检查OpenVPN状态: {e}")
        return None

def check_network_interfaces():
    """检查网络接口"""
    print_section("5. 检查网络接口")
    
    try:
        if platform.system().lower() == 'windows':
            result = subprocess.run(
                ['ipconfig'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            print(result.stdout)
            
            # 检查是否有10.10.x.x的接口（HTB VPN）
            if '10.10.' in result.stdout or '10.129.' in result.stdout:
                print("\n✅ 检测到HTB VPN接口")
                return True
            else:
                print("\n⚠️  未检测到HTB VPN接口 (10.10.x.x 或 10.129.x.x)")
                print("   请确保OpenVPN已连接")
                return False
        else:
            result = subprocess.run(
                ['ifconfig'],
                capture_output=True,
                text=True,
                timeout=5
            )
            print(result.stdout)
            return True
            
    except Exception as e:
        print(f"⚠️  无法检查网络接口: {e}")
        return None

def check_routing():
    """检查路由表"""
    print_section("6. 检查路由表")
    
    try:
        if platform.system().lower() == 'windows':
            result = subprocess.run(
                ['route', 'print'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # 只显示相关路由
            lines = result.stdout.split('\n')
            relevant_lines = [line for line in lines if '10.129' in line or '10.10' in line]
            
            if relevant_lines:
                print("HTB相关路由:")
                for line in relevant_lines:
                    print(f"  {line.strip()}")
                print("\n✅ 找到HTB路由")
                return True
            else:
                print("❌ 未找到HTB路由 (10.129.x.x)")
                print("   OpenVPN可能未正确配置")
                return False
        else:
            result = subprocess.run(
                ['route', '-n'],
                capture_output=True,
                text=True,
                timeout=5
            )
            print(result.stdout)
            return True
            
    except Exception as e:
        print(f"⚠️  无法检查路由表: {e}")
        return None

def provide_recommendations(results):
    """提供建议"""
    print_section("诊断结果和建议")
    
    ping_ok = results.get('ping', False)
    port_ok = results.get('port', False)
    telnet_ok = results.get('telnet', False)
    openvpn_ok = results.get('openvpn', False)
    network_ok = results.get('network', False)
    routing_ok = results.get('routing', False)
    
    print("\n状态总结:")
    print(f"  网络连通性: {'✅' if ping_ok else '❌'}")
    print(f"  端口23开放: {'✅' if port_ok else '❌'}")
    print(f"  Telnet响应: {'✅' if telnet_ok else '❌'}")
    print(f"  OpenVPN运行: {'✅' if openvpn_ok else '❌' if openvpn_ok is False else '⚠️ '}")
    print(f"  VPN接口存在: {'✅' if network_ok else '❌' if network_ok is False else '⚠️ '}")
    print(f"  路由配置: {'✅' if routing_ok else '❌' if routing_ok is False else '⚠️ '}")
    
    print("\n" + "=" * 60)
    print("建议:")
    print("=" * 60)
    
    if not openvpn_ok:
        print("\n🔴 优先级1: OpenVPN未运行")
        print("   1. 启动OpenVPN")
        print("   2. 连接到HTB VPN配置文件")
        print("   3. 等待连接成功")
        
    elif not network_ok or not routing_ok:
        print("\n🔴 优先级1: VPN配置问题")
        print("   1. 重新连接OpenVPN")
        print("   2. 检查.ovpn配置文件是否正确")
        print("   3. 查看OpenVPN日志")
        
    elif ping_ok and not port_ok:
        print("\n🟡 优先级2: 端口23不可达")
        print("   1. 在HTB网站上重启Meow机器")
        print("   2. 等待1-2分钟让机器完全启动")
        print("   3. 重新运行诊断")
        
    elif port_ok and not telnet_ok:
        print("\n🟡 优先级2: Telnet协议问题")
        print("   1. 尝试使用Windows内置telnet客户端:")
        print("      telnet 10.129.98.72 23")
        print("   2. 或使用PuTTY (更稳定)")
        print("   3. 手动登录: 用户名root, 密码为空")
        
    elif telnet_ok:
        print("\n🟢 一切正常!")
        print("   可以尝试攻击脚本:")
        print("   python backend/telnet_proper.py")
        print("\n   或手动连接:")
        print("   telnet 10.129.98.72 23")
        print("   用户名: root")
        print("   密码: (直接按回车)")
    
    print("\n" + "=" * 60)
    print("详细文档: backend/HTB_DIAGNOSTIC.md")
    print("=" * 60)

def main():
    target = "10.129.98.72"
    port = 23
    
    print("=" * 60)
    print("  HTB Meow 完整诊断工具")
    print("=" * 60)
    print(f"\n目标: {target}:{port}")
    print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # 运行所有检查
    results['ping'] = check_ping(target)
    results['port'] = check_port(target, port)
    results['telnet'] = test_telnet_connection(target, port)
    results['openvpn'] = check_openvpn()
    results['network'] = check_network_interfaces()
    results['routing'] = check_routing()
    
    # 提供建议
    provide_recommendations(results)
    
    print("\n诊断完成!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[*] 诊断被中断")
        sys.exit(0)
