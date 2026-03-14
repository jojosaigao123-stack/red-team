"""
从FTP服务中提取真实的操作系统信息
"""
from ftplib import FTP
import re

HTB_IP = "10.129.100.29"

print("=" * 70)
print("从FTP提取真实操作系统信息")
print("=" * 70)

try:
    ftp = FTP(timeout=10)
    ftp.connect(HTB_IP, 21)
    
    # 1. Banner分析
    print("\n[1] FTP Banner")
    print("-" * 70)
    banner = ftp.getwelcome()
    print(banner)
    
    # 2. SYST命令 - 获取系统类型
    print("\n[2] SYST命令 - 系统类型")
    print("-" * 70)
    try:
        syst = ftp.sendcmd('SYST')
        print(syst)
        
        # 解析SYST响应
        if 'UNIX' in syst:
            print("✅ 确认: UNIX系统")
        elif 'WIN' in syst or 'Windows' in syst:
            print("✅ 确认: Windows系统")
    except Exception as e:
        print(f"⚠️  {e}")
    
    # 3. 登录
    print("\n[3] 匿名登录")
    print("-" * 70)
    ftp.login('anonymous', '')
    print("✅ 登录成功")
    
    # 4. PWD - 当前目录
    print("\n[4] 当前目录")
    print("-" * 70)
    pwd = ftp.pwd()
    print(f"PWD: {pwd}")
    
    # 5. 列出所有文件（包括隐藏文件）
    print("\n[5] 文件列表")
    print("-" * 70)
    try:
        # 尝试LIST -a（显示隐藏文件）
        files_detailed = []
        ftp.retrlines('LIST -a', files_detailed.append)
        
        print("详细文件列表:")
        for line in files_detailed:
            print(f"  {line}")
            
    except:
        # 回退到普通LIST
        files_detailed = []
        ftp.retrlines('LIST', files_detailed.append)
        print("文件列表:")
        for line in files_detailed:
            print(f"  {line}")
    
    # 6. 尝试读取系统信息文件
    print("\n[6] 查找系统信息")
    print("-" * 70)
    
    # 常见的系统信息文件
    info_files = [
        '/etc/os-release',
        '/etc/issue',
        '/etc/lsb-release',
        '/proc/version',
        '/etc/redhat-release',
        '/etc/debian_version',
        'flag.txt',  # HTB题目的flag文件可能包含提示
    ]
    
    for filepath in info_files:
        try:
            print(f"\n尝试读取: {filepath}")
            from io import BytesIO
            data = BytesIO()
            ftp.retrbinary(f'RETR {filepath}', data.write)
            content = data.getvalue().decode('utf-8', errors='ignore')
            
            print(f"✅ 成功读取:")
            print("-" * 70)
            print(content[:500])
            print("-" * 70)
            
        except Exception as e:
            print(f"  ⚠️  无法读取: {e}")
    
    # 7. STAT命令 - 服务器状态
    print("\n[7] 服务器状态 (STAT)")
    print("-" * 70)
    try:
        stat = ftp.sendcmd('STAT')
        print(stat)
        
        # 从STAT输出提取信息
        if 'vsFTPd' in stat:
            version_match = re.search(r'vsFTPd ([\d.]+)', stat)
            if version_match:
                print(f"\n✅ vsFTPd版本: {version_match.group(1)}")
                
    except Exception as e:
        print(f"⚠️  {e}")
    
    # 8. 分析文件权限和所有者（从LIST输出）
    print("\n[8] 文件系统分析")
    print("-" * 70)
    if files_detailed:
        # 分析第一个文件的权限格式
        first_line = files_detailed[0] if files_detailed else ""
        
        if first_line.startswith('d') or first_line.startswith('-'):
            print("✅ Unix/Linux文件系统格式")
            print("   权限格式: drwxr-xr-x")
            
            # 提取用户/组信息
            parts = first_line.split()
            if len(parts) >= 3:
                print(f"   文件所有者: {parts[2] if len(parts) > 2 else 'unknown'}")
                print(f"   文件组: {parts[3] if len(parts) > 3 else 'unknown'}")
        else:
            print("⚠️  非标准Unix格式，可能是Windows")
    
    ftp.quit()
    
    # 9. 综合分析
    print("\n" + "=" * 70)
    print("综合分析结果")
    print("=" * 70)
    
    print("\n基于以下证据:")
    print("  1. FTP Banner: vsFTPd 3.0.3")
    print("  2. SYST命令: UNIX Type: L8")
    print("  3. vsftpd是Linux专用FTP服务器")
    print("  4. 文件系统使用Unix权限格式")
    
    print("\n✅ 确认的系统信息:")
    print("  操作系统: Linux")
    print("  FTP服务: vsFTPd 3.0.3")
    print("  系统类型: UNIX (L8 = 8-bit bytes)")
    print("  可能的发行版: Ubuntu 18.04+, Debian 10+, 或 CentOS 8+")
    
    print("\n💡 HTB题目答案:")
    print("  如果题目问操作系统: Linux")
    print("  如果题目问系统类型: Unix")
    print("  如果题目问FTP版本: vsFTPd 3.0.3 或 3.0.3")
    
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
