#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查管理员权限和nmap状态
"""

import subprocess
import sys
import os
import ctypes


def is_admin():
    """检查是否以管理员权限运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def check_nmap():
    """检查nmap是否可用"""
    nmap_path = r'D:\nmap\nmap.exe'
    
    print("\n" + "="*60)
    print("nmap检查")
    print("="*60)
    
    # 检查文件是否存在
    if not os.path.exists(nmap_path):
        print(f"❌ nmap不存在: {nmap_path}")
        return False
    
    print(f"✅ nmap文件存在: {nmap_path}")
    
    # 检查是否可执行
    try:
        result = subprocess.run(
            [nmap_path, '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✅ nmap可执行: {version}")
            return True
        else:
            print(f"❌ nmap执行失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ nmap检查失败: {e}")
        return False


def test_nmap_syn_scan():
    """测试nmap SYN扫描是否需要管理员权限"""
    nmap_path = r'D:\nmap\nmap.exe'
    
    print("\n" + "="*60)
    print("nmap SYN扫描测试")
    print("="*60)
    
    try:
        # 测试SYN扫描
        result = subprocess.run(
            [nmap_path, '-sS', '-p', '80', '127.0.0.1'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ SYN扫描成功 (有管理员权限)")
            return True
        else:
            error = result.stderr.lower()
            if 'requires root' in error or 'administrator' in error:
                print("❌ SYN扫描失败: 需要管理员权限")
                print(f"   错误: {result.stderr[:200]}")
                return False
            else:
                print(f"❌ SYN扫描失败: {result.stderr[:200]}")
                return False
                
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("系统权限和nmap状态检查")
    print("="*60)
    
    # 检查管理员权限
    print("\n" + "="*60)
    print("管理员权限检查")
    print("="*60)
    
    if is_admin():
        print("✅ 当前以管理员权限运行")
        admin_status = True
    else:
        print("❌ 当前以普通权限运行")
        print("   建议: 右键 restart_as_admin.bat -> 以管理员身份运行")
        admin_status = False
    
    # 检查nmap
    nmap_ok = check_nmap()
    
    # 测试SYN扫描
    if nmap_ok:
        syn_ok = test_nmap_syn_scan()
    else:
        syn_ok = False
    
    # 总结
    print("\n" + "="*60)
    print("诊断总结")
    print("="*60)
    
    if admin_status and nmap_ok and syn_ok:
        print("\n✅ 完美! 系统配置正确")
        print("   • 管理员权限: ✅")
        print("   • nmap可用: ✅")
        print("   • SYN扫描: ✅")
        print("\n   将使用nmap进行快速准确的扫描")
    elif not admin_status:
        print("\n⚠️  需要管理员权限")
        print("   • 管理员权限: ❌")
        print("   • nmap可用:", "✅" if nmap_ok else "❌")
        print("   • SYN扫描: ❌ (需要管理员权限)")
        print("\n   当前将使用Python扫描器 (较慢，可能有误报)")
        print("\n   解决方案:")
        print("   1. 关闭当前服务器")
        print("   2. 右键 backend/restart_as_admin.bat")
        print("   3. 选择 '以管理员身份运行'")
    elif not nmap_ok:
        print("\n❌ nmap不可用")
        print("   • 管理员权限:", "✅" if admin_status else "❌")
        print("   • nmap可用: ❌")
        print("\n   将使用Python扫描器 (较慢，可能有误报)")
    else:
        print("\n⚠️  配置异常")
        print("   请检查系统配置")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
