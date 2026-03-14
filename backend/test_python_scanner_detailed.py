#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细测试Python扫描器
实际扫描HTB靶机，输出详细日志
"""

import asyncio
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))


async def test_single_port_verbose(target: str, port: int):
    """详细测试单个端口"""
    print(f"\n{'='*70}")
    print(f"测试端口: {target}:{port}")
    print(f"{'='*70}")
    
    start = time.time()
    
    try:
        # 步骤1: 尝试连接
        print(f"[步骤1] 尝试TCP连接 (超时0.8秒)...")
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(target, port),
                timeout=0.8
            )
            elapsed = time.time() - start
            print(f"  ✅ 连接成功! 耗时: {elapsed:.3f}秒")
            
            # 步骤2: 尝试读取banner
            print(f"\n[步骤2] 尝试读取banner (超时0.3秒)...")
            banner_start = time.time()
            try:
                banner = await asyncio.wait_for(reader.read(100), timeout=0.3)
                banner_elapsed = time.time() - banner_start
                
                if banner and len(banner) > 0:
                    print(f"  ✅ 收到banner! 长度: {len(banner)} 字节, 耗时: {banner_elapsed:.3f}秒")
                    print(f"  内容预览: {banner[:80]}")
                    
                    # 尝试解码
                    try:
                        decoded = banner.decode('utf-8', errors='ignore')
                        print(f"  解码内容: {decoded[:100]}")
                    except:
                        print(f"  (无法解码)")
                    
                    writer.close()
                    await writer.wait_closed()
                    
                    print(f"\n[结论] 端口 {port} 开放 ✅ (有banner响应)")
                    return True
                else:
                    print(f"  ⚠️  收到空数据")
                    
            except asyncio.TimeoutError:
                banner_elapsed = time.time() - banner_start
                print(f"  ⚠️  超时 ({banner_elapsed:.3f}秒) - 服务未主动发送banner")
                
                # 步骤3: 检查是否是常见端口
                print(f"\n[步骤3] 检查是否是常见端口...")
                common_ports = [21, 22, 23, 25, 80, 443, 3306, 3389, 8080]
                if port in common_ports:
                    print(f"  ✅ 端口 {port} 在常见端口列表中")
                    writer.close()
                    await writer.wait_closed()
                    print(f"\n[结论] 端口 {port} 开放 ✅ (常见端口)")
                    return True
                else:
                    print(f"  ❌ 端口 {port} 不在常见端口列表中")
                    writer.close()
                    await writer.wait_closed()
                    print(f"\n[结论] 端口 {port} 关闭 ❌ (无banner且非常见端口)")
                    return False
            
        except ConnectionRefusedError:
            elapsed = time.time() - start
            print(f"  ❌ 连接被拒绝 (耗时: {elapsed:.3f}秒)")
            print(f"\n[结论] 端口 {port} 关闭 ❌ (连接被拒绝)")
            return False
            
        except asyncio.TimeoutError:
            elapsed = time.time() - start
            print(f"  ❌ 连接超时 (耗时: {elapsed:.3f}秒)")
            print(f"\n[结论] 端口 {port} 关闭/被过滤 ❌ (连接超时)")
            return False
            
    except Exception as e:
        elapsed = time.time() - start
        print(f"  ❌ 异常: {e} (耗时: {elapsed:.3f}秒)")
        print(f"\n[结论] 端口 {port} 错误 ❌")
        return False


async def test_port_range(target: str, ports: list):
    """测试一组端口"""
    print(f"\n{'='*70}")
    print(f"批量测试: {target}")
    print(f"端口列表: {ports}")
    print(f"{'='*70}")
    
    results = {}
    
    for port in ports:
        result = await test_single_port_verbose(target, port)
        results[port] = result
        await asyncio.sleep(0.2)  # 短暂延迟
    
    return results


async def main():
    """主函数"""
    print("\n" + "="*70)
    print("Python扫描器详细测试")
    print("="*70)
    
    target = "10.129.100.29"  # HTB Meow
    
    # 测试端口列表
    # 包含真实端口和假端口
    test_ports = [
        21,   # FTP - 真实
        22,   # SSH - 假的
        23,   # Telnet - 真实
        25,   # SMTP - 假的
        53,   # DNS - 假的
        80,   # HTTP - 假的
        110,  # POP3 - 假的
        143,  # IMAP - 假的
        443,  # HTTPS - 假的
        445,  # SMB - 假的
    ]
    
    print(f"\n目标: {target}")
    print(f"已知真实端口: 21 (FTP), 23 (Telnet)")
    print(f"测试端口数量: {len(test_ports)}")
    
    # 运行测试
    start_time = time.time()
    results = await test_port_range(target, test_ports)
    total_time = time.time() - start_time
    
    # 统计结果
    print("\n\n" + "="*70)
    print("测试结果汇总")
    print("="*70)
    
    open_ports = [p for p, is_open in results.items() if is_open]
    closed_ports = [p for p, is_open in results.items() if not is_open]
    
    print(f"\n总耗时: {total_time:.2f} 秒")
    print(f"平均每端口: {total_time/len(test_ports):.2f} 秒")
    
    print(f"\n开放端口 ({len(open_ports)}个):")
    for port in sorted(open_ports):
        status = "✅ 正确" if port in [21, 23] else "❌ 误报"
        print(f"  • {port:3d} {status}")
    
    print(f"\n关闭端口 ({len(closed_ports)}个):")
    for port in sorted(closed_ports):
        status = "✅ 正确" if port not in [21, 23] else "❌ 漏报"
        print(f"  • {port:3d} {status}")
    
    # 准确率分析
    print("\n" + "="*70)
    print("准确率分析")
    print("="*70)
    
    true_positives = len([p for p in open_ports if p in [21, 23]])  # 正确识别的开放端口
    false_positives = len([p for p in open_ports if p not in [21, 23]])  # 误报
    true_negatives = len([p for p in closed_ports if p not in [21, 23]])  # 正确识别的关闭端口
    false_negatives = len([p for p in closed_ports if p in [21, 23]])  # 漏报
    
    print(f"\n真阳性 (正确识别开放): {true_positives}")
    print(f"假阳性 (误报): {false_positives}")
    print(f"真阴性 (正确识别关闭): {true_negatives}")
    print(f"假阴性 (漏报): {false_negatives}")
    
    accuracy = (true_positives + true_negatives) / len(test_ports) * 100
    precision = true_positives / (true_positives + false_positives) * 100 if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) * 100 if (true_positives + false_negatives) > 0 else 0
    
    print(f"\n准确率 (Accuracy): {accuracy:.1f}%")
    print(f"精确率 (Precision): {precision:.1f}%")
    print(f"召回率 (Recall): {recall:.1f}%")
    
    # 问题分析
    print("\n" + "="*70)
    print("问题分析")
    print("="*70)
    
    if false_positives > 0:
        print(f"\n⚠️  发现 {false_positives} 个误报端口:")
        for port in [p for p in open_ports if p not in [21, 23]]:
            print(f"  • 端口 {port} - 连接成功但实际不开放")
        
        print(f"\n可能原因:")
        print(f"  1. 目标网络允许所有端口的TCP连接")
        print(f"  2. 但只有真实服务会发送banner")
        print(f"  3. 当前逻辑: 常见端口即使无banner也认为开放")
        
        print(f"\n建议:")
        print(f"  1. 使用nmap (以管理员权限运行)")
        print(f"  2. 或者移除常见端口白名单，只信任有banner的端口")
    
    if false_negatives > 0:
        print(f"\n⚠️  发现 {false_negatives} 个漏报端口:")
        for port in [p for p in closed_ports if p in [21, 23]]:
            print(f"  • 端口 {port} - 实际开放但未检测到")
    
    if false_positives == 0 and false_negatives == 0:
        print(f"\n✅ 完美! 没有误报和漏报")


if __name__ == "__main__":
    asyncio.run(main())
