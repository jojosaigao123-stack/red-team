#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试和修复历史功能
"""

import sys
import os
import json
from datetime import datetime
from pathlib import Path

# 添加路径
sys.path.insert(0, os.path.dirname(__file__))

from host_scanner.history_manager import get_history_manager
from host_scanner.models import (
    ScanResult, ScanStatus, OpenPort, ServiceInfo, CVEInfo, OSInfo
)


def test_history_save():
    """测试历史保存功能"""
    print("=" * 80)
    print("🧪 测试历史保存功能")
    print("=" * 80)
    
    # 创建测试扫描结果
    scan_result = ScanResult(
        scan_id="test_scan_001",
        target="127.0.0.1",
        start_time=datetime.now(),
        end_time=datetime.now(),
        status=ScanStatus.COMPLETED,
        duration=10.5
    )
    
    # 添加一些测试数据
    scan_result.open_ports = [
        OpenPort(port=80, protocol="tcp", state="open", service="http"),
        OpenPort(port=443, protocol="tcp", state="open", service="https"),
        OpenPort(port=3389, protocol="tcp", state="open", service="ms-wbt-server")
    ]
    
    scan_result.services = [
        ServiceInfo(
            port=80,
            service_name="Apache",
            version="2.4.49",
            banner="Apache/2.4.49 (Win64)",
            cpe="cpe:/a:apache:http_server:2.4.49"
        )
    ]
    
    scan_result.cves = [
        CVEInfo(
            cve_id="CVE-2021-41773",
            severity="CRITICAL",
            description="Apache HTTP Server 2.4.49 路径遍历漏洞",
            cvss_score=9.8,
            affected_versions=["2.4.49"],
            exploits_available=True,
            exploit_links=["https://github.com/exploit-db/exploitdb"]
        ),
        CVEInfo(
            cve_id="CVE-2020-0796",
            severity="CRITICAL",
            description="SMBGhost - Windows SMBv3 远程代码执行漏洞",
            cvss_score=10.0,
            affected_versions=["Windows 10 1903", "Windows 10 1909"],
            exploits_available=True,
            exploit_links=[]
        )
    ]
    
    scan_result.os_info = OSInfo(
        os_family="Windows",
        os_name="Windows 10",
        os_version="10.0.19041",
        confidence=95,
        ttl=128
    )
    
    scan_result.total_ports_scanned = 3
    scan_result.total_vulnerabilities = 2
    scan_result.critical_vulnerabilities = 2
    scan_result.risk_score = 95.0
    
    # 保存到历史
    print("\n📝 保存测试扫描结果...")
    try:
        history_manager = get_history_manager()
        history_manager.save_scan(scan_result)
        print("✅ 保存成功！")
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 验证保存
    print("\n🔍 验证保存的数据...")
    try:
        saved_scan = history_manager.get_scan("test_scan_001")
        if saved_scan:
            print("✅ 成功读取保存的扫描记录")
            print(f"   目标: {saved_scan['target']}")
            print(f"   状态: {saved_scan['status']}")
            print(f"   漏洞数: {saved_scan['total_vulnerabilities']}")
            print(f"   CVE数: {len(saved_scan['cves'])}")
            for cve in saved_scan['cves']:
                print(f"      - {cve['cve_id']}: {cve['description']}")
        else:
            print("❌ 无法读取保存的扫描记录")
            return False
    except Exception as e:
        print(f"❌ 读取失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 检查历史列表
    print("\n📋 检查历史列表...")
    try:
        history_list = history_manager.get_recent_scans(10)
        print(f"✅ 历史记录数: {len(history_list)}")
        for i, scan in enumerate(history_list, 1):
            print(f"   {i}. {scan['scan_id']}: {scan['target']} - {scan['status']}")
    except Exception as e:
        print(f"❌ 获取历史列表失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


def check_data_directory():
    """检查数据目录"""
    print("\n" + "=" * 80)
    print("📁 检查数据目录")
    print("=" * 80)
    
    data_dir = Path("data/scan_history")
    
    print(f"\n目录路径: {data_dir.absolute()}")
    print(f"目录存在: {data_dir.exists()}")
    
    if data_dir.exists():
        files = list(data_dir.glob("*"))
        print(f"文件数量: {len(files)}")
        
        if files:
            print("\n文件列表:")
            for f in files:
                size = f.stat().st_size if f.is_file() else 0
                print(f"  - {f.name} ({size} bytes)")
                
                # 如果是JSON文件，显示内容摘要
                if f.suffix == '.json' and f.name != 'index.json':
                    try:
                        with open(f, 'r', encoding='utf-8') as file:
                            data = json.load(file)
                            print(f"      目标: {data.get('target')}")
                            print(f"      状态: {data.get('status')}")
                            print(f"      CVE数: {len(data.get('cves', []))}")
                    except Exception as e:
                        print(f"      读取失败: {e}")
        else:
            print("⚠️  目录为空")
    else:
        print("⚠️  目录不存在，将创建...")
        data_dir.mkdir(parents=True, exist_ok=True)
        print("✅ 目录已创建")


def main():
    """主函数"""
    print("\n" + "=" * 80)
    print("🔧 历史功能测试和修复")
    print("=" * 80)
    
    # 检查数据目录
    check_data_directory()
    
    # 测试历史保存
    success = test_history_save()
    
    # 再次检查数据目录
    check_data_directory()
    
    print("\n" + "=" * 80)
    if success:
        print("✅ 历史功能测试通过！")
    else:
        print("❌ 历史功能存在问题")
    print("=" * 80)


if __name__ == "__main__":
    main()
