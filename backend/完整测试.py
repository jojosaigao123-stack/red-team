#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整测试 - 模拟服务器启动
"""

import sys
import os

print("=" * 60)
print("完整测试 - 模拟服务器启动")
print("=" * 60)

print("\n[1/4] 测试host_scanner模块...")
try:
    from host_scanner import get_orchestrator, ScanConfig, ScanMode
    print("✅ host_scanner模块导入成功")
except Exception as e:
    print(f"❌ 失败: {e}")
    sys.exit(1)

print("\n[2/4] 测试host_scan_api模块...")
try:
    from host_scan_api import register_host_scan_routes
    print("✅ host_scan_api模块导入成功")
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n[3/4] 创建FastAPI应用并注册路由...")
try:
    from fastapi import FastAPI
    app = FastAPI()
    
    print("  - 调用 register_host_scan_routes(app)...")
    register_host_scan_routes(app)
    print("  - 注册完成")
    
    # 检查路由
    routes = [(r.path, list(r.methods)) for r in app.routes if hasattr(r, 'path') and hasattr(r, 'methods')]
    host_routes = [r for r in routes if 'host-scan' in r[0]]
    
    print(f"\n✅ 找到 {len(host_routes)} 个主机扫描路由:")
    for path, methods in host_routes:
        print(f"     {', '.join(methods):10} {path}")
    
    if not host_routes:
        print("❌ 没有找到主机扫描路由！")
        sys.exit(1)
        
except Exception as e:
    print(f"❌ 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n[4/4] 测试main.py语法...")
try:
    import py_compile
    import os
    main_path = os.path.join(os.path.dirname(__file__), 'main.py')
    py_compile.compile(main_path, doraise=True)
    print("✅ main.py语法正确")
except Exception as e:
    print(f"❌ main.py有语法错误: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ 所有测试通过！")
print("=" * 60)
print("\n下一步: 重启服务器")
print("  cd backend")
print("  强制重启.bat")
print("=" * 60)
