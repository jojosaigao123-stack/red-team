#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试导入
"""

print("=" * 60)
print("测试host_scanner模块导入")
print("=" * 60)

try:
    print("\n[1/4] 导入 get_orchestrator...")
    from host_scanner import get_orchestrator
    print("✅ get_orchestrator 导入成功")
except Exception as e:
    print(f"❌ get_orchestrator 导入失败: {e}")
    import traceback
    traceback.print_exc()

try:
    print("\n[2/4] 导入 ScanConfig...")
    from host_scanner import ScanConfig
    print("✅ ScanConfig 导入成功")
except Exception as e:
    print(f"❌ ScanConfig 导入失败: {e}")
    import traceback
    traceback.print_exc()

try:
    print("\n[3/4] 导入 ScanMode...")
    from host_scanner import ScanMode
    print("✅ ScanMode 导入成功")
except Exception as e:
    print(f"❌ ScanMode 导入失败: {e}")
    import traceback
    traceback.print_exc()

try:
    print("\n[4/4] 测试完整导入语句...")
    from host_scanner import (
        get_orchestrator,
        ScanConfig as HostScanConfig,
        ScanMode
    )
    print("✅ 完整导入成功")
    print(f"   - get_orchestrator: {get_orchestrator}")
    print(f"   - HostScanConfig: {HostScanConfig}")
    print(f"   - ScanMode: {ScanMode}")
except Exception as e:
    print(f"❌ 完整导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("导入测试完成")
print("=" * 60)
