#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试历史记录API
"""

import requests

API_BASE = "http://localhost:8000"

def test_history_api():
    """测试历史API是否注册"""
    print("=" * 60)
    print("测试历史记录API")
    print("=" * 60)
    
    try:
        # 测试获取历史列表
        response = requests.get(f"{API_BASE}/api/host-scan/history")
        print(f"\n✅ 历史API响应: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 历史记录数量: {len(data.get('history', []))}")
            if data.get('history'):
                for scan in data['history'][:3]:
                    print(f"   - {scan['target']} ({scan['status']})")
        else:
            print(f"❌ API返回错误: {response.text}")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")

def test_history_manager():
    """测试历史管理器"""
    print("\n" + "=" * 60)
    print("测试历史管理器")
    print("=" * 60)
    
    try:
        from host_scanner.history_manager import get_history_manager
        
        manager = get_history_manager()
        print(f"✅ 历史管理器已加载")
        print(f"   历史目录: {manager.history_dir}")
        print(f"   索引文件: {manager.index_file}")
        print(f"   历史记录数: {len(manager.index)}")
        
    except Exception as e:
        print(f"❌ 加载失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_history_api()
    test_history_manager()
