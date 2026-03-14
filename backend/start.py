#!/usr/bin/env python3
"""
Start the Web Vulnerability Scanner backend server
"""

import uvicorn

if __name__ == "__main__":
    print("\n🔍 Web Vulnerability Scanner Backend")
    print("━" * 40)
    print("🌐 Open http://localhost:8000 in your browser")
    print("📚 API Docs: http://localhost:8000/docs")
    print("━" * 40 + "\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
