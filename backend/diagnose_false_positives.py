#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断端口扫描误报问题
分析为什么会检测到不存在的端口
"""

import asyncio
import socket
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


async def test_port_detailed(target: str, port: int):
    """详细测试单个端口"""
    print(f"\n{'='*60}")
    print(f"测试端口: {target}:{port}")
    print(f"{'='*60}")
    
    # 测试1: 基本连接
    print("\n1. 基本TCP连接测试...")
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(target, port),
            timeout=1.0
        )
        print(f"   ✅ 连接成功")
        
        # 测试2: 读取banner
        print("\n2. Banner读取测试...")
        try:
            banner = await asyncio.wait_for(reader.read(100), timeout=0.5)
            if banner:
                print(f"   ✅ 收到数据: {len(banner)} 字节")
                print(f"   内容: {banner[:50]}")
            else:
                print(f"   ⚠️  未收到数据")
        except asyncio.TimeoutError:
            print(f"   ⚠️  超时 - 服务未主动发送数据")
        
        # 测试3: 发送探测
        print("\n3. 探测数据测试...")
        try:
            writer.write(b'HELLO\r\n')
            await writer.drain()
            response = await asyncio.wait_for(reader.read(100), timeout=0.5)
            if response:
                print(f"   ✅ 收到响应: {len(response)} 字节")
                print(f"   内容: {response[:50]}")
            else:
                print(f"   ⚠️  未收到响应")
        except asyncio.TimeoutError:
            print(f"   ⚠️  超时 - 服务未响应探测")
        
        writer.close()
        await writer.wait_closed()
        
        print(f"\n结论: 端口 {port} 可以连接，但可能是误报")
        return "可疑"
        
    except ConnectionRefusedError:
        print(f"   ❌ 连接被拒绝 - 端口关闭")
        return "关闭"
    except asyncio.TimeoutError:
        print(f"   ❌ 连接超时 - 端口可能被过滤")
        return "超时"
    except Exception as e:
        print(f"   ❌ 错误: {e}")
        return "错误"


async def test_real_vs_fake_ports(target: str):
    """对比真实端口和假端口的行为"""
    print("\n" + "="*60)
    print("真实端口 vs 假端口对比")
    print("="*60)
    
    # 已知真实端口
    real_ports = [21, 23]  # HTB Meow的真实端口
    
    # 可疑端口（被误报的）
    fake_ports = [22, 25, 53, 80, 110, 143, 443, 445]
    
    print("\n测试真实端口:")
    for port in real_ports:
        result = await test_port_detailed(target, port)
        await asyncio.sleep(0.5)
    
    print("\n\n测试可疑端口 (前3个):")
    for port in fake_ports[:3]:
        result = await test_port_detailed(target, port)
        await asyncio.sleep(0.5)


async def test_connection_behavior(target: str, port: int):
    """测试连接行为的细节"""
    print(f"\n详细连接行为测试: {target}:{port}")
    
    try:
        # 创建原始socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.0)
        
        print(f"  1. 尝试连接...")
        result = sock.connect_ex((target, port))
        
        if result == 0:
            print(f"     ✅ connect_ex返回0 (成功)")
            
            # 尝试接收数据
            sock.settimeout(0.5)
            try:
                data = sock.recv(100)
                if data:
                    print(f"     ✅ 收到数据: {len(data)} 字节")
                else:
                    print(f"     ⚠️  recv返回空")
            except socket.timeout:
                print(f"     ⚠️  recv超时")
            except Exception as e:
                print(f"     ❌ recv错误: {e}")
        else:
            print(f"     ❌ connect_ex返回{result} (失败)")
        
        sock.close()
        
    except Exception as e:
        print(f"     ❌ 异常: {e}")


async def main():
    """主函数"""
    print("\n" + "="*60)
    print("端口扫描误报诊断工具")
    print("="*60)
    
    target = input("\n请输入目标IP (默认: 10.129.100.29): ").strip() or "10.129.100.29"
    
    print(f"\n目标: {target}")
    print("已知真实端口: 21 (FTP), 23 (Telnet)")
    
    # 运行对比测试
    await test_real_vs_fake_ports(target)
    
    # 总结
    print("\n\n" + "="*60)
    print("诊断总结")
    print("="*60)
    
    print("""
可能的误报原因:

1. 网络环境特殊
   • HTB的网络可能对所有端口返回连接成功
   • 但真实服务会发送banner，假端口不会

2. Python扫描器逻辑
   • 如果只检查"能否连接"，会产生误报
   • 需要检查"是否有数据响应"

3. 解决方案
   ✅ 方案1: 以管理员权限运行，使用nmap (推荐)
      • nmap有更复杂的服务识别逻辑
      • 准确率95%+
      
   ✅ 方案2: 改进Python扫描器验证逻辑
      • 不仅检查连接，还要检查banner
      • 对于没有banner的端口，只信任常见端口
      
   ✅ 方案3: 使用智能过滤
      • 当端口数>50时自动过滤
      • 只保留有服务名的端口

建议操作:
1. 运行: python backend/check_admin_and_nmap.py
2. 如果没有管理员权限，右键 restart_as_admin.bat
3. 重新扫描，应该就准确了
    """)


if __name__ == "__main__":
    asyncio.run(main())
