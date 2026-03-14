import urllib.request

url = "https://raw.githubusercontent.com/python/cpython/3.11/Lib/telnetlib.py"
print(f"下载 {url}")

response = urllib.request.urlopen(url)
code = response.read()

with open("telnetlib.py", "wb") as f:
    f.write(code)

print("下载完成: telnetlib.py")
