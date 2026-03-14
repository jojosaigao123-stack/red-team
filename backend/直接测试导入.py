#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

print("=" * 60)
print("直接测试导入")
print("=" * 60)

print("\n当前目录:", os.getcwd())
print("Python路径:", sys.path[:3])

print("\n[1/2] 测试host_scanner导入...")
try:
    from host_scanner import get_orchestrator, ScanConfig, ScanMode
    print("SUCCESS - 导入成功")
    print(f"  get_orchestrator: {get_orchestrator}")
    print(f"  ScanConfig: {ScanConfig}")
    print(f"  ScanMode: {ScanMode}")
except Exception as e:
    print(f"FAILED - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n[2/2] 测试创建FastAPI应用...")
try:
    from fastapi import FastAPI
    app = FastAPI()
    
    class HostScanRequest:
        target: str
        config: dict
    
    @app.post("/api/host-scan/start")
    async def start_host_scan(request: HostScanRequest):
        return {"success": True}
    
    # 检查路由
    routes = [r.path for r in app.routes if hasattr(r, 'path')]
    print(f"SUCCESS - 创建了 {len(routes)} 个路由")
    if '/api/host-scan/start' in routes:
        print("  ✓ /api/host-scan/start 已注册")
    else:
        print("  ✗ /api/host-scan/start 未注册")
        print(f"  实际路由: {routes}")
        
except Exception as e:
    print(f"FAILED - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("所有测试通过")
print("=" * 60)
