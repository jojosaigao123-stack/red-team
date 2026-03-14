#!/usr/bin/env python3
"""
启动Web漏洞扫描器服务
"""

import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动 Web 漏洞扫描器服务")
    print("=" * 60)
    print()
    print("📍 服务地址: http://localhost:8000")
    print("📚 API文档: http://localhost:8000/docs")
    print("🔬 CVE验证: 扫描完成后点击CVE漏洞查看详情")
    print()
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    print()
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
