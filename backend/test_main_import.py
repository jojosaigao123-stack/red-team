#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试main.py导入
"""

print("=" * 60)
print("测试main.py导入")
print("=" * 60)

try:
    print("\n导入main模块...")
    import main
    print("✅ main模块导入成功")
    
    print("\n检查API端点...")
    routes = [(r.path, list(r.methods)) for r in main.app.routes if hasattr(r, 'path') and hasattr(r, 'methods')]
    host_routes = [r for r in routes if 'host-scan' in r[0]]
    
    print(f"\n找到 {len(host_routes)} 个主机扫描API端点:")
    for path, methods in host_routes:
        print(f"  {', '.join(methods):10} {path}")
    
    if host_routes:
        print("\n✅ 主机扫描API端点已注册")
    else:
        print("\n❌ 没有找到主机扫描API端点")
        
except Exception as e:
    print(f"\n❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
