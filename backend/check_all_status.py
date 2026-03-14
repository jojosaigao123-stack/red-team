#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查前后端完整状态
"""

print("="*70)
print("🔍 前后端功能完整性检查")
print("="*70)

# ============================================================================
# 后端检查
# ============================================================================
print("\n" + "="*70)
print("📡 后端API检查")
print("="*70)

backend_apis = {
    'Telnet (23)': {
        'file': 'telnet_api.py',
        'endpoints': ['/api/telnet/exploit', '/api/telnet/brute-force']
    },
    'FTP (21)': {
        'file': 'ftp_api.py',
        'endpoints': ['/api/ftp/exploit', '/api/ftp/brute-force', '/api/ftp/read']
    },
    'SSH (22)': {
        'file': 'ssh_api.py',
        'endpoints': ['/api/ssh/exploit', '/api/ssh/brute-force', '/api/ssh/execute']
    },
    'SMB (445)': {
        'file': 'windows_services_api.py',
        'endpoints': ['/api/windows/smb/exploit', '/api/windows/smb/execute']
    },
    'RDP (3389)': {
        'file': 'windows_services_api.py',
        'endpoints': ['/api/windows/rdp/exploit']
    },
    'MSRPC (135)': {
        'file': 'windows_services_api.py',
        'endpoints': ['/api/windows/msrpc/exploit']
    },
    'NetBIOS (139)': {
        'file': 'windows_services_api.py',
        'endpoints': ['/api/windows/netbios/exploit']
    },
    'WinRM (5985)': {
        'file': 'windows_services_api.py',
        'endpoints': ['/api/windows/winrm/exploit', '/api/windows/winrm/execute']
    }
}

import os

backend_status = {}
for service, info in backend_apis.items():
    file_path = info['file']
    exists = os.path.exists(file_path)
    backend_status[service] = exists
    
    status = "✅" if exists else "❌"
    print(f"{status} {service:20} - {file_path}")
    for endpoint in info['endpoints']:
        print(f"   └─ {endpoint}")

# ============================================================================
# 前端检查
# ============================================================================
print("\n" + "="*70)
print("🎨 前端功能检查")
print("="*70)

frontend_functions = {
    'Telnet (23)': 'attackTelnet',
    'FTP (21)': 'attackFTP',
    'SSH (22)': 'attackSSH',
    'SMB (445)': 'attackSMB',
    'RDP (3389)': 'attackRDP',
    'MSRPC (135)': 'attackMSRPC',
    'NetBIOS (139)': 'attackNetBIOS',
    'WinRM (5985)': 'attackWinRM'
}

# 检查app.js是否存在
app_js_path = '../src/web/public/app.js'
if os.path.exists(app_js_path):
    with open(app_js_path, 'r', encoding='utf-8') as f:
        app_js_content = f.read()
    
    frontend_status = {}
    for service, func_name in frontend_functions.items():
        has_function = f'async function {func_name}' in app_js_content
        frontend_status[service] = has_function
        
        status = "✅" if has_function else "❌"
        print(f"{status} {service:20} - {func_name}()")
else:
    print("❌ app.js文件不存在")
    frontend_status = {s: False for s in frontend_functions}

# ============================================================================
# 依赖检查
# ============================================================================
print("\n" + "="*70)
print("📦 依赖库检查")
print("="*70)

dependencies = {
    'paramiko': 'SSH攻击',
    'impacket': 'SMB/MSRPC/NetBIOS攻击',
    'pywinrm': 'WinRM攻击',
    'ftplib': 'FTP攻击（标准库）',
    'telnetlib': 'Telnet攻击（标准库）'
}

dep_status = {}
for lib, usage in dependencies.items():
    try:
        if lib == 'ftplib' or lib == 'telnetlib':
            __import__(lib)
            dep_status[lib] = True
            print(f"✅ {lib:20} - {usage}")
        elif lib == 'pywinrm':
            __import__('winrm')
            dep_status[lib] = True
            print(f"✅ {lib:20} - {usage}")
        else:
            __import__(lib)
            dep_status[lib] = True
            print(f"✅ {lib:20} - {usage}")
    except ImportError:
        dep_status[lib] = False
        print(f"❌ {lib:20} - {usage} (未安装)")

# ============================================================================
# API注册检查
# ============================================================================
print("\n" + "="*70)
print("🔗 API注册检查")
print("="*70)

if os.path.exists('main.py'):
    with open('main.py', 'r', encoding='utf-8') as f:
        main_py_content = f.read()
    
    api_registrations = {
        'Telnet API': 'from telnet_api import',
        'FTP API': 'from ftp_api import',
        'SSH API': 'from ssh_api import',
        'Windows Services API': 'from windows_services_api import'
    }
    
    reg_status = {}
    for api_name, import_str in api_registrations.items():
        is_registered = import_str in main_py_content
        reg_status[api_name] = is_registered
        
        status = "✅" if is_registered else "❌"
        print(f"{status} {api_name}")
else:
    print("❌ main.py文件不存在")
    reg_status = {a: False for a in api_registrations}

# ============================================================================
# 总结
# ============================================================================
print("\n" + "="*70)
print("📊 总结")
print("="*70)

backend_ok = sum(backend_status.values())
backend_total = len(backend_status)
print(f"\n后端API: {backend_ok}/{backend_total} 个服务已实现")

frontend_ok = sum(frontend_status.values())
frontend_total = len(frontend_status)
print(f"前端功能: {frontend_ok}/{frontend_total} 个按钮已实现")

dep_ok = sum(dep_status.values())
dep_total = len(dep_status)
print(f"依赖库: {dep_ok}/{dep_total} 个已安装")

reg_ok = sum(reg_status.values())
reg_total = len(reg_status)
print(f"API注册: {reg_ok}/{reg_total} 个已注册")

print("\n" + "="*70)

if backend_ok == backend_total and frontend_ok == frontend_total and dep_ok == dep_total and reg_ok == reg_total:
    print("🎉 前后端功能完全就绪！")
    print("\n✅ 所有功能:")
    print("  - 8个服务的后端API")
    print("  - 8个服务的前端按钮")
    print("  - 所有依赖库已安装")
    print("  - 所有API已注册")
    print("\n🚀 可以开始使用了！")
else:
    print("⚠️  部分功能未完成")
    
    if backend_ok < backend_total:
        print(f"\n后端缺失: {backend_total - backend_ok} 个API")
    if frontend_ok < frontend_total:
        print(f"前端缺失: {frontend_total - frontend_ok} 个按钮")
    if dep_ok < dep_total:
        print(f"依赖缺失: {dep_total - dep_ok} 个库")
    if reg_ok < reg_total:
        print(f"注册缺失: {reg_total - reg_ok} 个API")

print("="*70)
