"""
使用Nmap进行精确的OS检测
"""
import subprocess
import re

HTB_IP = "10.129.100.29"
NMAP_PATH = "D:\\nmap\\nmap.exe"  # D盘的nmap路径

print("=" * 70)
print("Nmap OS检测 - 获取精确的系统信息")
print("=" * 70)

# 方法1: Nmap OS检测 (-O)
print("\n[方法1] Nmap OS指纹识别 (-O)")
print("-" * 70)
try:
    cmd = [NMAP_PATH, '-O', '-Pn', '--osscan-guess', HTB_IP]
    print(f"执行命令: {' '.join(cmd)}\n")
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=120
    )
    
    output = result.stdout
    print(output)
    
    # 提取关键信息
    print("\n" + "=" * 70)
    print("提取的关键信息")
    print("=" * 70)
    
    # OS details
    os_match = re.search(r'OS details: (.+)', output)
    if os_match:
        print(f"✅ OS详细信息: {os_match.group(1)}")
    
    # Running
    running_match = re.search(r'Running: (.+)', output)
    if running_match:
        print(f"✅ 运行系统: {running_match.group(1)}")
    
    # OS CPE
    cpe_match = re.search(r'OS CPE: (.+)', output)
    if cpe_match:
        print(f"✅ CPE标识: {cpe_match.group(1)}")
    
    # Aggressive OS guesses
    aggressive_section = re.search(r'Aggressive OS guesses:(.*?)(?=\n\n|\nNetwork Distance)', output, re.DOTALL)
    if aggressive_section:
        print(f"\n激进猜测:")
        guesses = aggressive_section.group(1).strip().split('\n')
        for guess in guesses[:3]:  # 显示前3个
            print(f"  {guess.strip()}")
    
except FileNotFoundError:
    print(f"❌ Nmap未找到: {NMAP_PATH}")
    print("   请确认nmap.exe的路径")
except subprocess.TimeoutExpired:
    print("❌ Nmap超时")
except Exception as e:
    print(f"❌ 错误: {e}")

# 方法2: Nmap服务版本检测 (-sV)
print("\n[方法2] Nmap服务版本检测 (-sV)")
print("-" * 70)
try:
    cmd = [NMAP_PATH, '-sV', '--version-intensity', '9', '-p21', HTB_IP]
    print(f"执行命令: {' '.join(cmd)}\n")
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=60
    )
    
    output = result.stdout
    print(output)
    
    # 提取服务版本
    service_match = re.search(r'21/tcp\s+open\s+ftp\s+(.+)', output)
    if service_match:
        print(f"\n✅ FTP服务详情: {service_match.group(1)}")
    
except Exception as e:
    print(f"❌ 错误: {e}")

# 方法3: Nmap脚本扫描 (--script)
print("\n[方法3] Nmap脚本扫描 (ftp-anon, ftp-syst)")
print("-" * 70)
try:
    cmd = [NMAP_PATH, '-p21', '--script', 'ftp-anon,ftp-syst', HTB_IP]
    print(f"执行命令: {' '.join(cmd)}\n")
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=30
    )
    
    output = result.stdout
    print(output)
    
except Exception as e:
    print(f"❌ 错误: {e}")

print("\n" + "=" * 70)
print("总结")
print("=" * 70)
print("Nmap OS检测提供的是最权威的操作系统识别结果")
print("基于TCP/IP栈指纹、服务版本、行为特征等多维度分析")
print("=" * 70)
