#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
模拟服务器启动，捕获所有输出
"""

import sys
import io

print("=" * 60)
print("模拟服务器启动")
print("=" * 60)

# 捕获所有输出
old_stdout = sys.stdout
old_stderr = sys.stderr
stdout_capture = io.StringIO()
stderr_capture = io.StringIO()

try:
    sys.stdout = stdout_capture
    sys.stderr = stderr_capture
    
    # 导入main模块（这会执行所有顶层代码）
    import main
    
finally:
    sys.stdout = old_stdout
    sys.stderr = old_stderr

# 打印捕获的输出
stdout_text = stdout_capture.getvalue()
stderr_text = stderr_capture.getvalue()

print("\n[标准输出]")
print(stdout_text)

if stderr_text:
    print("\n[错误输出]")
    print(stderr_text)

# 检查关键信息
print("\n[检查关键信息]")
if "[DEBUG] 开始导入 host_scanner 模块" in stdout_text:
    print("✓ 看到导入开始")
else:
    print("✗ 没有看到导入开始")

if "[DEBUG] host_scanner 模块导入成功" in stdout_text:
    print("✓ 导入成功")
else:
    print("✗ 导入失败或未完成")

if "主机扫描API端点已加载" in stdout_text:
    print("✓ API端点已加载")
else:
    print("✗ API端点未加载")

# 检查路由
print("\n[检查路由]")
routes = [(r.path, list(r.methods)) for r in main.app.routes if hasattr(r, 'path') and hasattr(r, 'methods')]
host_routes = [r for r in routes if 'host-scan' in r[0]]

print(f"找到 {len(host_routes)} 个主机扫描API端点")
for path, methods in host_routes:
    print(f"  {', '.join(methods):10} {path}")

print("\n" + "=" * 60)
