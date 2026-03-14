import requests
import os

# 设置代理
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'

proxies = {
    'http': 'http://127.0.0.1:7890',
    'https': 'http://127.0.0.1:7890'
}

try:
    print("测试连接 51cg1.com...")
    r = requests.get('http://51cg1.com', timeout=10, proxies=proxies)
    print(f"✅ 连接成功!")
    print(f"Status: {r.status_code}")
    print(f"Server: {r.headers.get('Server')}")
    print(f"Size: {len(r.text)} bytes")
    print(f"\n前200字符:")
    print(r.text[:200])
except Exception as e:
    print(f"❌ 连接失败: {e}")
