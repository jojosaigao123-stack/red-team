#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试单个端口 - 详细日志
"""

import asyncio
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))


async def test_port_detailed(target: str, port: int):
    """详细测试单个端口"""
    print(f"\n{'='*70}")
    print(f"测试端口: {target}:{port}")
    print(f"{'='*70}\n")
    
    start_time = time.time()
    
    try:
        # 步骤1: TCP连接
        print(f"[步骤1] 尝试TCP连接 (超时5秒)...")
        connect_start = time.time()
        
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(target, port),
            timeout=5.0
        )
        
        connect_time = time.time() - connect_start
        print(f"  ✅ 连接成功! 耗时: {connect_time:.3f}秒")
        
        # 步骤2: 尝试读取banner
        print(f"\n[步骤2] 尝试读取banner (超时3秒)...")
        banner_start = time.time()
        
        try:
            banner = await asyncio.wait_for(reader.read(512), timeout=3.0)
            banner_time = time.time() - banner_start
            
            if banner and len(banner) > 0:
                print(f"  ✅ 收到banner! 长度: {len(banner)} 字节, 耗时: {banner_time:.3f}秒")
                print(f"  内容: {banner[:100]}")
                
                writer.close()
                await writer.wait_closed()
                
                total_time = time.time() - start_time
                print(f"\n[结论] 端口 {port} 开放 ✅ (总耗时: {total_time:.3f}秒)")
                return True
            else:
                print(f"  ⚠️  收到空数据")
                
        except asyncio.TimeoutError:
            banner_time = time.time() - banner_start
            print(f"  ⚠️  超时 ({banner_time:.3f}秒) - 服务未主动发送banner")
        
        # 步骤3: 发送HTTP请求
        print(f"\n[步骤3] 发送HTTP GET请求...")
        probe_start = time.time()
        
        try:
            writer.write(b'GET / HTTP/1.0\r\n\r\n')
            await writer.drain()
            print(f"  ✅ 请求已发送")
            
            print(f"  等待响应 (超时3秒)...")
            response = await asyncio.wait_for(reader.read(512), timeout=3.0)
            probe_time = time.time() - probe_start
            
            if response and len(response) > 0:
                print(f"  ✅ 收到响应! 长度: {len(response)} 字节, 耗时: {probe_time:.3f}秒")
                print(f"  内容: {response[:100]}")
                
                writer.close()
                await writer.wait_closed()
                
                total_time = time.time() - start_time
                print(f"\n[结论] 端口 {port} 开放 ✅ (总耗时: {total_time:.3f}秒)")
                return True
            else:
                print(f"  ⚠️  收到空响应")
                
        except asyncio.TimeoutError:
            probe_time = time.time() - probe_start
            print(f"  ❌ 超时 ({probe_time:.3f}秒) - 无响应")
        except Exception as e:
            print(f"  ❌ 错误: {e}")
        
        writer.close()
        await writer.wait_closed()
        
        total_time = time.time() - start_time
        print(f"\n[结论] 端口 {port} 关闭/假开放 ❌ (总耗时: {total_time:.3f}秒)")
        return False
        
    except ConnectionRefusedError:
        elapsed = time.time() - start_time
        print(f"  ❌ 连接被拒绝 (耗时: {elapsed:.3f}秒)")
        print(f"\n[结论] 端口 {port} 关闭 ❌")
        return False
        
    except asyncio.TimeoutError:
        elapsed = time.time() - start_time
        print(f"  ❌ 连接超时 (耗时: {elapsed:.3f}秒)")
        print(f"\n[结论] 端口 {port} 关闭/被过滤 ❌")
        return False
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"  ❌ 异常: {e} (耗时: {elapsed:.3f}秒)")
        print(f"\n[结论] 端口 {port} 错误 ❌")
        return False


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("单端口详细测试")
    print("="*70)
    
    target = "10.129.100.169"
    
    # 测试常见端口
    test_ports = [21, 22, 80, 135, 139, 445, 3389, 5985]
    
    print(f"\n目标: {target}")
    print(f"测试端口: {test_ports}")
    print(f"网络延迟: ~600ms (ping测试)")
    
    results = {}
    for port in test_ports:
        result = await test_port_detailed(target, port)
        results[port] = result
        await asyncio.sleep(0.5)
    
    # 总结
    print(f"\n\n{'='*70}")
    print("测试总结")
    print(f"{'='*70}\n")
    
    open_ports = [p for p, is_open in results.items() if is_open]
    closed_ports = [p for p, is_open in results.items() if not is_open]
    
    print(f"开放端口 ({len(open_ports)}个): {open_ports}")
    print(f"关闭端口 ({len(closed_ports)}个): {closed_ports}")
    
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
