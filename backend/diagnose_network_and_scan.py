#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
综合诊断: 网络连通性 + 扫描问题
"""

import subprocess
import asyncio
import socket
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


def check_network_connectivity(target: str):
    """检查网络连通性"""
    print("\n" + "="*70)
    print("网络连通性检查")
    print("="*70)
    
    # 1. Ping测试
    print(f"\n1. Ping测试: {target}")
    try:
        result = subprocess.run(
            ['ping', '-n', '2', target],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if '无法访问' in result.stdout or 'unreachable' in result.stdout.lower():
            print(f"  ❌ 无法访问目标主机")
            print(f"  可能原因: VPN断开、路由问题、防火墙阻止")
            return False
        elif '超时' in result.stdout or 'timeout' in result.stdout.lower():
            print(f"  ⚠️  请求超时")
            return False
        elif '丢失 = 0' in result.stdout or 'loss = 0%' in result.stdout.lower():
            print(f"  ✅ Ping成功")
            return True
        else:
            print(f"  ⚠️  Ping结果不确定")
            print(f"  输出: {result.stdout[:200]}")
            return False
            
    except Exception as e:
        print(f"  ❌ Ping失败: {e}")
        return False


def check_htb_vpn():
    """检查HTB VPN状态"""
    print("\n2. HTB VPN检查")
    
    # 检查路由表
    try:
        result = subprocess.run(
            ['netstat', '-rn'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if '10.129' in result.stdout or '10.10.14' in result.stdout:
            print(f"  ✅ 检测到HTB路由 (10.129.x.x)")
            
            # 提取网关
            for line in result.stdout.split('\n'):
                if '10.129' in line:
                    print(f"  路由: {line.strip()}")
            
            return True
        else:
            print(f"  ❌ 未检测到HTB路由")
            print(f"  可能原因: VPN未连接")
            return False
            
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        return False


def check_clash_proxy():
    """检查Clash代理"""
    print("\n3. Clash代理检查")
    
    # 检查常见Clash端口
    clash_ports = [7890, 7891, 9090]
    
    for port in clash_ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        result = sock.connect_ex(('127.0.0.1', port))
        sock.close()
        
        if result == 0:
            print(f"  ⚠️  检测到Clash在端口 {port}")
            print(f"  建议: 配置Clash规则，让HTB流量直连")
            return True
    
    print(f"  ✅ 未检测到Clash代理")
    return False


async def test_direct_connection(target: str, port: int):
    """测试直接TCP连接"""
    print(f"\n4. 直接TCP连接测试: {target}:{port}")
    
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(target, port),
            timeout=3.0
        )
        
        print(f"  ✅ 连接成功!")
        
        # 尝试读取数据
        try:
            data = await asyncio.wait_for(reader.read(100), timeout=1.0)
            if data:
                print(f"  ✅ 收到数据: {len(data)} 字节")
                print(f"  内容: {data[:50]}")
            else:
                print(f"  ⚠️  未收到数据")
        except asyncio.TimeoutError:
            print(f"  ⚠️  读取超时")
        
        writer.close()
        await writer.wait_closed()
        return True
        
    except ConnectionRefusedError:
        print(f"  ❌ 连接被拒绝")
        return False
    except asyncio.TimeoutError:
        print(f"  ❌ 连接超时")
        return False
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        return False


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("网络和扫描综合诊断")
    print("="*70)
    
    target = "10.129.100.29"
    
    # 1. 网络连通性
    network_ok = check_network_connectivity(target)
    
    # 2. HTB VPN
    vpn_ok = check_htb_vpn()
    
    # 3. Clash代理
    clash_detected = check_clash_proxy()
    
    # 4. 直接连接测试
    if network_ok:
        print("\n" + "="*70)
        print("端口连接测试")
        print("="*70)
        
        # 测试已知开放的端口
        await test_direct_connection(target, 21)  # FTP
        await test_direct_connection(target, 23)  # Telnet
    
    # 总结
    print("\n\n" + "="*70)
    print("诊断总结")
    print("="*70)
    
    if not network_ok:
        print("\n❌ 网络不通!")
        print("\n可能原因:")
        print("  1. HTB VPN未连接或已断开")
        print("  2. 网络路由配置问题")
        print("  3. 防火墙阻止连接")
        
        print("\n解决方案:")
        print("  1. 检查HTB VPN连接状态")
        print("  2. 重新连接VPN: openvpn --config lab_xxx.ovpn")
        print("  3. 检查防火墙设置")
        
    elif not vpn_ok:
        print("\n⚠️  网络通但未检测到HTB路由")
        print("\n建议:")
        print("  • 确认VPN已正确连接")
        print("  • 检查路由表: netstat -rn")
        
    elif clash_detected:
        print("\n⚠️  检测到Clash代理")
        print("\n建议:")
        print("  • 配置Clash规则，让HTB流量直连")
        print("  • 或临时关闭Clash进行测试")
        
    else:
        print("\n✅ 网络配置正常")
        print("\n如果扫描仍有问题:")
        print("  1. 以管理员权限运行服务器")
        print("  2. 使用nmap进行扫描")
        print("  3. 检查扫描日志")
    
    # 关于之前的误报
    print("\n" + "="*70)
    print("关于之前的扫描结果")
    print("="*70)
    
    print("""
你之前看到的那些"开放端口"(21,22,23,25,53,80,110,143,443,445)，
可能的情况:

1. 当时网络是通的，现在断了
   • 需要重新连接VPN

2. 使用了不同的扫描方法
   • nmap vs Python扫描器
   • 不同的验证逻辑

3. Clash代理干扰
   • 代理可能返回假的连接成功
   • 需要配置规则让HTB流量直连

建议:
1. 先确保网络通畅 (ping通)
2. 然后以管理员权限运行服务器
3. 使用nmap扫描 (更准确)
    """)


if __name__ == "__main__":
    asyncio.run(main())
