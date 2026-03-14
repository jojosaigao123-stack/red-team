#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查扫描日志和历史
"""

import sys
import os
from pathlib import Path

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

from host_scanner import get_orchestrator
from host_scanner.history_manager import get_history_manager


def check_active_scans():
    """检查活动扫描"""
    print("=" * 80)
    print("🔍 检查活动扫描")
    print("=" * 80)
    
    orchestrator = get_orchestrator()
    
    print(f"\n活动扫描数: {len(orchestrator.active_scans)}")
    
    if orchestrator.active_scans:
        for scan_id, scan_result in orchestrator.active_scans.items():
            print(f"\n扫描ID: {scan_id}")
            print(f"  目标: {scan_result.target}")
            print(f"  状态: {scan_result.status.value}")
            print(f"  开始时间: {scan_result.start_time}")
            print(f"  结束时间: {scan_result.end_time}")
            print(f"  开放端口: {len(scan_result.open_ports)}")
            print(f"  服务: {len(scan_result.services)}")
            print(f"  CVE: {len(scan_result.cves)}")
            
            if scan_result.errors:
                print(f"  错误:")
                for error in scan_result.errors:
                    print(f"    - {error}")
    else:
        print("⚠️  没有活动扫描")


def check_history():
    """检查历史记录"""
    print("\n" + "=" * 80)
    print("📋 检查历史记录")
    print("=" * 80)
    
    history_manager = get_history_manager()
    
    # 检查数据目录
    data_dir = Path("data/scan_history")
    print(f"\n数据目录: {data_dir.absolute()}")
    print(f"目录存在: {data_dir.exists()}")
    
    if data_dir.exists():
        files = list(data_dir.glob("*.json"))
        print(f"JSON文件数: {len(files)}")
        
        if files:
            print("\n文件列表:")
            for f in sorted(files, key=lambda x: x.stat().st_mtime, reverse=True):
                mtime = f.stat().st_mtime
                from datetime import datetime
                mtime_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
                print(f"  - {f.name} (修改时间: {mtime_str})")
    
    # 检查历史列表
    print("\n历史记录列表:")
    history_list = history_manager.get_recent_scans(20)
    
    if history_list:
        print(f"找到 {len(history_list)} 条记录:\n")
        for i, scan in enumerate(history_list, 1):
            print(f"{i}. {scan['scan_id']}")
            print(f"   目标: {scan['target']}")
            print(f"   状态: {scan['status']}")
            print(f"   开始: {scan['start_time']}")
            print(f"   漏洞: {scan['total_vulnerabilities']}")
            print()
    else:
        print("⚠️  没有历史记录")


def main():
    """主函数"""
    print("\n" + "=" * 80)
    print("🔧 扫描日志和历史检查")
    print("=" * 80)
    
    check_active_scans()
    check_history()
    
    print("\n" + "=" * 80)
    print("✅ 检查完成")
    print("=" * 80)


if __name__ == "__main__":
    main()
