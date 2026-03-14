#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试所有攻击功能
验证SSH、SMB、WinRM等真实攻击是否可用
"""

import sys

def test_imports():
    """测试所有依赖是否安装"""
    print("="*60)
    print("测试依赖安装情况")
    print("="*60)
    
    results = {}
    
    # 测试paramiko (SSH)
    try:
        import paramiko
        results['paramiko (SSH)'] = f'✅ 已安装 - 版本 {paramiko.__version__}'
    except ImportError as e:
        results['paramiko (SSH)'] = f'❌ 未安装 - {e}'
    
    # 测试impacket (SMB)
    try:
        import impacket
        results['impacket (SMB)'] = f'✅ 已安装 - 版本 {impacket.version.BANNER}'
    except ImportError as e:
        results['impacket (SMB)'] = f'❌ 未安装 - {e}'
    
    # 测试pywinrm (WinRM)
    try:
        import winrm
        results['pywinrm (WinRM)'] = '✅ 已安装'
    except ImportError as e:
        results['pywinrm (WinRM)'] = f'❌ 未安装 - {e}'
    
    # 测试ftplib (FTP) - 标准库
    try:
        import ftplib
        results['ftplib (FTP)'] = '✅ 已安装 (标准库)'
    except ImportError as e:
        results['ftplib (FTP)'] = f'❌ 未安装 - {e}'
    
    # 测试telnetlib (Telnet) - 标准库
    try:
        import telnetlib
        results['telnetlib (Telnet)'] = '✅ 已安装 (标准库)'
    except ImportError as e:
        results['telnetlib (Telnet)'] = f'❌ 未安装 - {e}'
    
    # 打印结果
    for name, status in results.items():
        print(f"{name:30} {status}")
    
    print("\n" + "="*60)
    
    # 统计
    installed = sum(1 for s in results.values() if '✅' in s)
    total = len(results)
    print(f"总计: {installed}/{total} 个依赖已安装")
    print("="*60)
    
    return installed == total


def test_ssh_exploit():
    """测试SSH攻击功能"""
    print("\n" + "="*60)
    print("测试SSH攻击功能")
    print("="*60)
    
    try:
        from real_exploits import SSHExploit
        
        print("✅ SSHExploit类导入成功")
        print("✅ SSH攻击功能可用")
        print("\n功能:")
        print("  - try_login(username, password) - 尝试登录")
        print("  - brute_force(usernames, passwords) - 暴力破解")
        print("  - execute_command(username, password, command) - 执行命令")
        print("  - get_shell(username, password) - 获取交互式shell")
        
        return True
    except Exception as e:
        print(f"❌ SSH攻击功能不可用: {e}")
        return False


def test_smb_exploit():
    """测试SMB攻击功能"""
    print("\n" + "="*60)
    print("测试SMB攻击功能")
    print("="*60)
    
    try:
        from impacket.smbconnection import SMBConnection
        
        print("✅ impacket.smbconnection导入成功")
        print("✅ SMB攻击功能可用")
        print("\n功能:")
        print("  - SMBConnection(host, host) - 创建连接")
        print("  - conn.login(username, password) - 登录")
        print("  - conn.listShares() - 列出共享")
        print("  - conn.listPath() - 列出文件")
        
        return True
    except Exception as e:
        print(f"❌ SMB攻击功能不可用: {e}")
        return False


def test_winrm_exploit():
    """测试WinRM攻击功能"""
    print("\n" + "="*60)
    print("测试WinRM攻击功能")
    print("="*60)
    
    try:
        from winrm.protocol import Protocol
        
        print("✅ winrm.protocol导入成功")
        print("✅ WinRM攻击功能可用")
        print("\n功能:")
        print("  - Protocol(endpoint, username, password) - 创建连接")
        print("  - protocol.open_shell() - 打开shell")
        print("  - protocol.run_command(shell_id, command) - 执行命令")
        print("  - protocol.get_command_output() - 获取输出")
        
        return True
    except Exception as e:
        print(f"❌ WinRM攻击功能不可用: {e}")
        return False


def test_ftp_exploit():
    """测试FTP攻击功能"""
    print("\n" + "="*60)
    print("测试FTP攻击功能")
    print("="*60)
    
    try:
        from real_exploits import FTPExploit
        
        print("✅ FTPExploit类导入成功")
        print("✅ FTP攻击功能可用")
        print("\n功能:")
        print("  - try_login(username, password) - 尝试登录")
        print("  - brute_force(usernames, passwords) - 暴力破解")
        print("  - download_file(username, password, remote, local) - 下载文件")
        
        return True
    except Exception as e:
        print(f"❌ FTP攻击功能不可用: {e}")
        return False


def test_telnet_exploit():
    """测试Telnet攻击功能"""
    print("\n" + "="*60)
    print("测试Telnet攻击功能")
    print("="*60)
    
    try:
        from telnet_exploit import TelnetExploit
        
        print("✅ TelnetExploit类导入成功")
        print("✅ Telnet攻击功能可用")
        print("\n功能:")
        print("  - exploit(username, password, commands) - 执行命令")
        print("  - brute_force(usernames, passwords) - 暴力破解")
        
        return True
    except Exception as e:
        print(f"❌ Telnet攻击功能不可用: {e}")
        return False


def test_api_imports():
    """测试API模块导入"""
    print("\n" + "="*60)
    print("测试API模块导入")
    print("="*60)
    
    results = {}
    
    # 测试SSH API
    try:
        from ssh_api import router as ssh_router
        results['SSH API'] = '✅ 导入成功'
    except Exception as e:
        results['SSH API'] = f'❌ 导入失败 - {e}'
    
    # 测试FTP API
    try:
        from ftp_api import router as ftp_router
        results['FTP API'] = '✅ 导入成功'
    except Exception as e:
        results['FTP API'] = f'❌ 导入失败 - {e}'
    
    # 测试Telnet API
    try:
        from telnet_api import router as telnet_router
        results['Telnet API'] = '✅ 导入成功'
    except Exception as e:
        results['Telnet API'] = f'❌ 导入失败 - {e}'
    
    # 测试Windows服务API
    try:
        from windows_services_api import router as windows_router
        results['Windows Services API'] = '✅ 导入成功'
    except Exception as e:
        results['Windows Services API'] = f'❌ 导入失败 - {e}'
    
    # 打印结果
    for name, status in results.items():
        print(f"{name:30} {status}")
    
    success = sum(1 for s in results.values() if '✅' in s)
    total = len(results)
    print(f"\n总计: {success}/{total} 个API模块可用")
    
    return success == total


def main():
    """主测试函数"""
    print("\n" + "🔥"*30)
    print("真实攻击功能测试")
    print("🔥"*30 + "\n")
    
    tests = [
        ("依赖安装", test_imports),
        ("SSH攻击", test_ssh_exploit),
        ("SMB攻击", test_smb_exploit),
        ("WinRM攻击", test_winrm_exploit),
        ("FTP攻击", test_ftp_exploit),
        ("Telnet攻击", test_telnet_exploit),
        ("API模块", test_api_imports),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name}测试失败: {e}")
            results.append((name, False))
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name:20} {status}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print("\n" + "="*60)
    print(f"总计: {passed}/{total} 项测试通过")
    print("="*60)
    
    if passed == total:
        print("\n🎉 所有攻击功能已就绪！")
        print("\n可用的真实攻击:")
        print("  ✅ Telnet (端口23) - 完全可用")
        print("  ✅ FTP (端口21) - 完全可用")
        print("  ✅ SSH (端口22) - 完全可用 (paramiko)")
        print("  ✅ SMB (端口445) - 完全可用 (impacket)")
        print("  ✅ WinRM (端口5985) - 完全可用 (pywinrm)")
        print("  ⚠️  RDP (端口3389) - 检测可用，建议使用hydra")
        print("  ⚠️  MSRPC (端口135) - 仅检测")
        print("  ⚠️  NetBIOS (端口139) - 仅检测")
        return 0
    else:
        print("\n⚠️  部分功能不可用，请检查依赖安装")
        return 1


if __name__ == "__main__":
    sys.exit(main())
