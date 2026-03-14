#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Web扫描器
"""

import asyncio
from host_scanner import get_web_scanner, OpenPort, ServiceInfo

async def test_web_scanner():
    """测试Web扫描器"""
    print("=" * 60)
    print("测试Web扫描器")
    print("=" * 60)
    print()
    
    # 创建Web扫描器
    scanner = get_web_scanner()
    
    # 测试1: 识别Web端口
    print("测试1: 识别Web端口")
    print("-" * 60)
    
    open_ports = [
        OpenPort(port=80, service='http'),
        OpenPort(port=443, service='https'),
        OpenPort(port=22, service='ssh'),
        OpenPort(port=3306, service='mysql'),
        OpenPort(port=8080, service='http-proxy'),
    ]
    
    web_ports = scanner.identify_web_ports(open_ports)
    print(f"识别到 {len(web_ports)} 个Web端口: {web_ports}")
    print()
    
    # 测试2: 扫描单个Web服务
    print("测试2: 扫描Web服务")
    print("-" * 60)
    
    # 测试本地服务（如果有的话）
    test_urls = [
        'http://127.0.0.1:80',
        'http://localhost:8000',
    ]
    
    for url in test_urls:
        print(f"\n扫描: {url}")
        result = await scanner.scan_web_service(url)
        print(f"  URL: {result.get('url')}")
        print(f"  漏洞数: {len(result.get('vulnerabilities', []))}")
        if 'error' in result:
            print(f"  错误: {result['error']}")
    
    print()
    
    # 测试3: 批量扫描
    print("测试3: 批量扫描Web端口")
    print("-" * 60)
    
    target = '127.0.0.1'
    web_ports_to_scan = [80, 8000, 8080]
    
    print(f"目标: {target}")
    print(f"端口: {web_ports_to_scan}")
    print()
    
    results = await scanner.scan_all_web_ports(target, web_ports_to_scan)
    print(f"扫描完成，共 {len(results)} 个结果")
    
    for i, result in enumerate(results, 1):
        print(f"\n  [{i}] {result.get('url')}")
        if 'error' in result:
            print(f"      错误: {result['error']}")
        else:
            print(f"      漏洞: {len(result.get('vulnerabilities', []))}")
    
    print()
    
    # 测试4: 快速检查
    print("测试4: 快速可用性检查")
    print("-" * 60)
    
    check_urls = [
        'http://127.0.0.1:80',
        'http://127.0.0.1:8000',
        'http://127.0.0.1:9999',  # 不存在的端口
    ]
    
    for url in check_urls:
        is_alive = await scanner.quick_web_check(url)
        status = "✅ 可访问" if is_alive else "❌ 不可访问"
        print(f"  {url}: {status}")
    
    print()
    
    print("=" * 60)
    print("测试完成!")
    print("=" * 60)
    print()
    print("注意:")
    print("- Web扫描器已集成现有scanner.py")
    print("- 自动识别HTTP/HTTPS端口")
    print("- 支持并发扫描多个端口")
    print()

if __name__ == '__main__':
    asyncio.run(test_web_scanner())
