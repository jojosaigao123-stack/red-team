#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
将最后一次扫描保存到历史
"""

import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

from host_scanner import get_orchestrator
from host_scanner.history_manager import get_history_manager


def save_last_scan():
    """保存最后一次扫描到历史"""
    print("=" * 80)
    print("💾 保存最后一次扫描到历史")
    print("=" * 80)
    
    orchestrator = get_orchestrator()
    history_manager = get_history_manager()
    
    # 获取所有活动扫描
    if not orchestrator.active_scans:
        print("\n⚠️  没有活动扫描")
        return False
    
    # 获取最后一次扫描
    scan_ids = list(orchestrator.active_scans.keys())
    last_scan_id = scan_ids[-1]
    scan_result = orchestrator.active_scans[last_scan_id]
    
    print(f"\n找到扫描: {last_scan_id}")
    print(f"  目标: {scan_result.target}")
    print(f"  状态: {scan_result.status.value}")
    print(f"  开放端口: {len(scan_result.open_ports)}")
    print(f"  服务: {len(scan_result.services)}")
    print(f"  CVE: {len(scan_result.cves)}")
    print(f"  目录: {len(scan_result.directories)}")
    
    # 保存到历史
    print("\n💾 保存到历史...")
    try:
        history_manager.save_scan(scan_result)
        print("✅ 保存成功！")
        
        # 验证
        saved = history_manager.get_scan(last_scan_id)
        if saved:
            print(f"✅ 验证成功，历史记录已保存")
            print(f"   CVE数: {len(saved['cves'])}")
            print(f"   目录数: {len(saved['directories'])}")
        else:
            print("❌ 验证失败，无法读取保存的记录")
            return False
            
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 检查历史列表
    print("\n📋 历史记录列表:")
    history_list = history_manager.get_recent_scans(10)
    for i, scan in enumerate(history_list, 1):
        print(f"  {i}. {scan['scan_id']}: {scan['target']} - {scan['status']}")
    
    return True


if __name__ == "__main__":
    success = save_last_scan()
    
    print("\n" + "=" * 80)
    if success:
        print("✅ 完成！现在刷新前端页面查看历史")
    else:
        print("❌ 失败")
    print("=" * 80)
