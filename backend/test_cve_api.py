#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试CVE Exploit API
"""

import requests
import json


def test_cve_api():
    """测试CVE API"""
    
    base_url = "http://localhost:8000"
    
    print("=" * 60)
    print("🎯 测试CVE Exploit API")
    print("=" * 60)
    print()
    
    # 测试1: 获取CVE的exploit列表
    print("📋 测试1: 获取CVE-2020-0796的exploit列表")
    print("-" * 60)
    
    try:
        response = requests.get(f"{base_url}/api/cve/CVE-2020-0796/exploits")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API响应成功")
            print(f"✅ CVE ID: {data['cve_id']}")
            print(f"✅ 有可用exploit: {data['has_exploits']}")
            print(f"✅ Exploit数量: {len(data['exploits'])}")
            print()
            
            for exp in data['exploits']:
                print(f"   [{exp['index']}] {exp['name']}")
                print(f"       描述: {exp['description']}")
                print(f"       类型: {exp['payload_type']}")
                print()
        else:
            print(f"❌ API请求失败: {response.status_code}")
            print(f"   响应: {response.text}")
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    
    # 测试2: 获取INFO-GATHERING的exploit列表
    print("📋 测试2: 获取INFO-GATHERING的exploit列表")
    print("-" * 60)
    
    try:
        response = requests.get(f"{base_url}/api/cve/INFO-GATHERING/exploits")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API响应成功")
            print(f"✅ CVE ID: {data['cve_id']}")
            print(f"✅ 有可用exploit: {data['has_exploits']}")
            print(f"✅ Exploit数量: {len(data['exploits'])}")
            print()
            
            for exp in data['exploits'][:3]:  # 只显示前3个
                print(f"   [{exp['index']}] {exp['name']}")
                print(f"       描述: {exp['description']}")
                print()
            
            if len(data['exploits']) > 3:
                print(f"   ... 还有{len(data['exploits']) - 3}个exploit")
        else:
            print(f"❌ API请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    
    # 测试3: 执行一个快速的exploit
    print("📋 测试3: 执行快速exploit (查看本地用户)")
    print("-" * 60)
    
    try:
        payload = {
            "cve_id": "INFO-GATHERING",
            "exploit_index": 2,  # 本地用户列表
            "target": "127.0.0.1",
            "timeout": 30
        }
        
        response = requests.post(
            f"{base_url}/api/cve/exploit",
            json=payload,
            timeout=35
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Exploit执行成功")
            print(f"✅ Exploit名称: {data.get('exploit_name', 'N/A')}")
            print(f"✅ 描述: {data.get('description', 'N/A')}")
            print(f"✅ 执行状态: {'成功' if data.get('success') else '失败'}")
            
            if data.get('success'):
                output = data.get('output', '')
                if output:
                    print(f"\n📊 输出结果 (前300字符):")
                    print("-" * 60)
                    print(output[:300])
                    if len(output) > 300:
                        print(f"... (还有{len(output) - 300}个字符)")
            else:
                print(f"\n❌ 错误: {data.get('error', 'Unknown')}")
        else:
            print(f"❌ API请求失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
    except Exception as e:
        print(f"❌ 错误: {e}")
    
    print()
    print("=" * 60)
    print("✅ API测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    test_cve_api()
