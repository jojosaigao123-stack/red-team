#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查Clash VPN是否干扰HTB连接
"""

import socket
import subprocess
import time

def check_clash():
    """检查Clash是否运行"""
    print("=" * 60)
    print("检查Clash VPN状态")
    print("=" * 60)
    
    try:
        result = subprocess.run(
            ['tasklist'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if 'clash' in result.stdout.lower():
            print("[!] Clash VPN 正在运行!")
            print("\n在tasklist中找到的Clash进程:")
            for line in result.stdout.split('\n'):
                if 'clash' in line.lower():
                    print(f"  {line.strip()}")
            
            print("\n" + "=" * 60)
            print("⚠️  Clash可能干扰HTB连接!")
            print("=" * 60)
            print("\nClash VPN可能会:")
            print("1. 劫持到HTB的流量")
            print("2. 修改数据包")
            print("3. 阻止某些协议")
            print("4. 导致连接超时")
            
            return True
        else:
            print("[+] Clash VPN 未运行")
            return False
            
    except Exception as e:
        print(f"[-] 检查失败: {e}")
        return None

def check_routing():
    """检查路由表"""
    print("\n" + "=" * 60)
    print("检查路由表")
    print("=" * 60)
    
    try:
        result = subprocess.run(
            ['route', 'print'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        # 查找HTB相关路由
        htb_routes = []
        for line in result.stdout.split('\n'):
            if '10.129' in line or '10.10' in line:
                htb_routes.append(line.strip())
        
        if htb_routes:
            print("[+] 找到HTB路由:")
            for route in htb_routes:
                print(f"  {route}")
        else:
            print("[-] 未找到HTB路由 (10.129.x.x 或 10.10.x.x)")
            print("    OpenVPN可能未正确配置")
        
        return len(htb_routes) > 0
        
    except Exception as e:
        print(f"[-] 检查失败: {e}")
        return None

def test_direct_connection():
    """测试直接连接"""
    print("\n" + "=" * 60)
    print("测试直接TCP连接")
    print("=" * 60)
    
    host = "10.129.98.72"
    port = 23
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        
        print(f"[*] 连接到 {host}:{port}...")
        start = time.time()
        sock.connect((host, port))
        elapsed = time.time() - start
        
        print(f"[+] TCP连接成功! 耗时: {elapsed:.3f}秒")
        
        # 尝试接收数据
        print("[*] 等待数据 (5秒)...")
        sock.settimeout(5)
        
        try:
            data = sock.recv(4096)
            if data:
                print(f"[+] 接收到数据: {len(data)} 字节")
                print(f"    HEX: {data.hex()[:50]}...")
                sock.close()
                return True
            else:
                print("[-] 连接关闭，未收到数据")
                sock.close()
                return False
        except socket.timeout:
            print("[-] 接收超时，未收到数据")
            sock.close()
            return False
            
    except Exception as e:
        print(f"[-] 连接失败: {e}")
        return False

def main():
    print("=" * 60)
    print("HTB连接诊断 - Clash干扰检查")
    print("=" * 60)
    print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # 检查Clash
    clash_running = check_clash()
    
    # 检查路由
    has_routes = check_routing()
    
    # 测试连接
    can_connect = test_direct_connection()
    
    # 总结
    print("\n" + "=" * 60)
    print("诊断总结")
    print("=" * 60)
    
    print(f"\nClash VPN运行: {'是 ⚠️' if clash_running else '否 ✅'}")
    print(f"HTB路由存在: {'是 ✅' if has_routes else '否 ❌'}")
    print(f"TCP连接成功: {'是 ✅' if can_connect else '否 ❌'}")
    print(f"接收到数据: {'是 ✅' if can_connect else '否 ❌'}")
    
    print("\n" + "=" * 60)
    print("建议")
    print("=" * 60)
    
    if clash_running and not can_connect:
        print("\n🔴 强烈建议: 临时关闭Clash VPN")
        print("\n原因:")
        print("- Clash正在运行")
        print("- 无法接收Telnet数据")
        print("- Clash可能劫持了HTB流量")
        
        print("\n解决方案:")
        print("1. 关闭Clash VPN (右键系统托盘图标 -> 退出)")
        print("2. 保持OpenVPN运行")
        print("3. 重新测试连接")
        print("4. 攻击完成后可以重新启动Clash")
        
        print("\n或者配置Clash跳过HTB网段:")
        print("在Clash配置中添加:")
        print("  rules:")
        print("    - IP-CIDR,10.10.0.0/16,DIRECT")
        print("    - IP-CIDR,10.129.0.0/16,DIRECT")
        
    elif not has_routes:
        print("\n🔴 OpenVPN未正确连接")
        print("\n解决方案:")
        print("1. 检查OpenVPN是否运行")
        print("2. 重新连接OpenVPN")
        print("3. 确认使用正确的.ovpn配置文件")
        
    elif can_connect:
        print("\n🟢 连接正常!")
        print("\n可以运行攻击脚本:")
        print("  python backend/meow_final_attack.py")
        
    else:
        print("\n🟡 连接问题")
        print("\n可能的原因:")
        print("1. HTB机器未启动")
        print("2. 网络延迟过高")
        print("3. 防火墙阻止")
        
        print("\n解决方案:")
        print("1. 访问 https://app.hackthebox.com")
        print("2. 检查Meow机器状态")
        print("3. 如果未启动，点击'Spawn Machine'")

if __name__ == "__main__":
    main()
