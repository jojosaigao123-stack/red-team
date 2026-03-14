#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查API端点
"""

import sys
sys.path.insert(0, '.')

print("检查main.py中的API端点...")
print("=" * 60)

# 导入main模块
try:
    import main
    app = main.app
    
    # 获取所有路由
    routes = []
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            routes.append((route.path, list(route.methods)))
    
    # 查找主机扫描相关的路由
    host_scan_routes = [r for r in routes if 'host-scan' in r[0]]
    
    print(f"\n找到 {len(host_scan_routes)} 个主机扫描API端点:\n")
    for path, methods in host_scan_routes:
        print(f"  {', '.join(methods):10} {path}")
    
    if not host_scan_routes:
        print("❌ 没有找到主机扫描API端点！")
        print("\n可能的原因:")
        print("1. main.py中的主机扫描API代码有语法错误")
        print("2. 导入失败")
        print("3. 代码没有被执行")
    else:
        print("\n✅ 主机扫描API端点已注册")
        print("\n如果Web界面仍然404，请重启服务器:")
        print("  python main.py")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
