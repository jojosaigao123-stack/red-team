"""
直接测试nmap扫描结果
"""
import subprocess

HTB_IP = "10.129.100.29"
NMAP_PATH = "D:\\nmap\\nmap.exe"

print("=" * 70)
print("直接测试nmap扫描")
print("=" * 70)

# 测试1: 扫描前100个端口
print("\n[测试1] 扫描端口1-100")
print("-" * 70)
cmd = [NMAP_PATH, '-sT', '-p', '1-100', '-Pn', '--open', HTB_IP]
print(f"命令: {' '.join(cmd)}\n")

result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
print(result.stdout)

# 测试2: 只扫描常见端口
print("\n[测试2] 只扫描常见端口")
print("-" * 70)
cmd = [NMAP_PATH, '-sT', '-p', '21,22,23,80,443', '-Pn', '--open', HTB_IP]
print(f"命令: {' '.join(cmd)}\n")

result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
print(result.stdout)

# 测试3: 检查端口987-1000
print("\n[测试3] 检查端口987-1000（页面显示这些都开放）")
print("-" * 70)
cmd = [NMAP_PATH, '-sT', '-p', '987-1000', '-Pn', '--open', '-v', HTB_IP]
print(f"命令: {' '.join(cmd)}\n")

result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
print(result.stdout)

print("\n" + "=" * 70)
print("分析")
print("=" * 70)
print("如果端口987-1000都显示open，说明是nmap误报")
print("如果只有21或23显示open，说明是代码解析问题")
print("=" * 70)
