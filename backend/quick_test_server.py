#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速测试服务器启动
"""

import sys
import os

# 设置UTF-8编码
if sys.platform == 'win32':
    os.system('chcp 65001 >nul')

print("=" * 60)
print("快速测试服务器")
print("=" * 60)

# 测试导入
print("\n[1/3] 测试host_scanner导入...")
try:
    from host_scanner import get_orchestrator, ScanConfig, ScanMode
    print("OK - host_scanner模块导入成功")
except Exception as e:
    print(f"FAIL - {e}")
    sys.exit(1)

# 测试FastAPI应用
print("\n[2/3] 测试FastAPI应用...")
try:
    import main
    print("OK - main模块导入成功")
except Exception as e:
    print(f"FAIL - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 检查路由
print("\n[3/3] 检查API路由...")
try:
    routes = [(r.path, list(r.methods)) for r in main.app.routes if hasattr(r, 'path') and hasattr(r, 'methods')]
    host_routes = [r for r in routes if 'host-scan' in r[0]]
    
    print(f"找到 {len(host_routes)} 个主机扫描API端点:")
    for path, methods in host_routes:
        print(f"  {', '.join(methods):10} {path}")
    
    if host_routes:
        print("\nOK - 主机扫描API端点已注册")
    else:
        print("\nFAIL - 没有找到主机扫描API端点")
        sys.exit(1)
        
except Exception as e:
    print(f"FAIL - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("所有测试通过！服务器可以启动")
print("=" * 60)
