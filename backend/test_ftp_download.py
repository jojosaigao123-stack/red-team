"""
测试FTP下载和查看功能
"""

import requests
import json
import base64

API_BASE = "http://localhost:8000"

def test_ftp_read():
    """测试FTP读取文本文件"""
    print("=" * 50)
    print("测试 FTP 读取文本文件")
    print("=" * 50)
    
    response = requests.post(
        f"{API_BASE}/api/ftp/read",
        json={
            "host": "127.0.0.1",
            "port": 21,
            "username": "anonymous",
            "password": "",
            "path": "/",
            "filename": "readme.txt",
            "timeout": 5
        }
    )
    
    result = response.json()
    print(f"状态码: {response.status_code}")
    
    if result.get("success"):
        print(f"✅ 读取成功")
        print(f"文件名: {result['filename']}")
        print(f"大小: {result['size']} 字节")
        print(f"内容预览: {result['content'][:100]}...")
    else:
        print(f"❌ 读取失败: {result.get('error', 'unknown')}")
    
    print()

def test_ftp_download():
    """测试FTP下载文件"""
    print("=" * 50)
    print("测试 FTP 下载文件")
    print("=" * 50)
    
    response = requests.post(
        f"{API_BASE}/api/ftp/download",
        json={
            "host": "127.0.0.1",
            "port": 21,
            "username": "anonymous",
            "password": "",
            "path": "/",
            "filename": "test.txt",
            "timeout": 5
        }
    )
    
    result = response.json()
    print(f"状态码: {response.status_code}")
    
    if result.get("success"):
        print(f"✅ 下载成功")
        print(f"文件名: {result['filename']}")
        print(f"大小: {result['size']} 字节")
        print(f"Base64长度: {len(result['content'])} 字符")
        
        # 解码验证
        try:
            content = base64.b64decode(result['content'])
            print(f"解码后大小: {len(content)} 字节")
            print(f"内容预览: {content[:100]}")
        except Exception as e:
            print(f"❌ 解码失败: {e}")
    else:
        print(f"❌ 下载失败: {result.get('error', 'unknown')}")
    
    print()

def main():
    print("\n" + "=" * 50)
    print("FTP下载和查看功能测试")
    print("=" * 50 + "\n")
    
    print("📝 新增功能:")
    print("1. POST /api/ftp/read - 读取文本文件")
    print("2. POST /api/ftp/download - 下载任意文件")
    print("3. 前端 ftpViewFile() - 查看文件内容")
    print("4. 前端 ftpDownloadFile() - 下载文件到本地")
    print()
    
    # 测试API
    test_ftp_read()
    test_ftp_download()
    
    print("=" * 50)
    print("✅ 功能测试完成")
    print("=" * 50)
    print()
    print("📌 用户操作:")
    print("1. 刷新浏览器 (Ctrl+F5)")
    print("2. 扫描FTP服务器")
    print("3. 点击'一键攻击'")
    print("4. 点击'📁 打开文件浏览器'")
    print("5. 点击文件名或'👁️ 查看'按钮 → 查看内容")
    print("6. 点击'⬇️ 下载'按钮 → 下载文件")
    print()

if __name__ == "__main__":
    main()
