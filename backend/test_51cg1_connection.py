"""测试51cg1.com连接"""
import requests

urls = [
    "http://51cg1.com",
    "https://51cg1.com",
    "http://198.18.0.18",
]

for url in urls:
    try:
        print(f"\n测试: {url}")
        response = requests.get(url, timeout=5, verify=False)
        print(f"✓ 状态码: {response.status_code}")
        print(f"✓ Server: {response.headers.get('Server', 'Unknown')}")
        print(f"✓ Content-Length: {len(response.text)}")
        print(f"✓ 可以访问!")
        break
    except Exception as e:
        print(f"✗ 失败: {e}")
