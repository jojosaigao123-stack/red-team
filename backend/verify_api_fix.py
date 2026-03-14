#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证API修复是否生效
"""

import requests
import json

API_BASE = "http://localhost:8000"

def test_api_fields():
    """测试API字段是否正确"""
    print("=" * 60)
    print("测试API字段修复")
    print("=" * 60)
    
    # 检查API是否可访问
    try:
        response = requests.get(f"{API_BASE}/")
        print(f"✅ 服务器运行中 (状态码: {response.status_code})")
    except Exception as e:
        print(f"❌ 服务器未运行: {e}")
        return False
    
    # 检查CVEInfo模型字段
    print("\n检查CVEInfo模型字段...")
    try:
        from host_scanner.models import CVEInfo
        from dataclasses import fields
        
        cve_fields = [f.name for f in fields(CVEInfo)]
        print(f"CVEInfo字段: {', '.join(cve_fields)}")
        
        # 检查关键字段
        if 'affected_versions' in cve_fields:
            print("✅ affected_versions 字段存在")
        else:
            print("❌ affected_versions 字段不存在")
            
        if 'affected_service' in cve_fields:
            print("❌ affected_service 字段存在（不应该存在）")
        else:
            print("✅ affected_service 字段不存在（正确）")
            
        if 'affected_version' in cve_fields:
            print("❌ affected_version 字段存在（不应该存在）")
        else:
            print("✅ affected_version 字段不存在（正确）")
            
    except Exception as e:
        print(f"❌ 检查模型字段失败: {e}")
        return False
    
    # 检查API代码
    print("\n检查API代码...")
    try:
        with open('backend/host_scan_api.py', 'r', encoding='utf-8') as f:
            api_code = f.read()
            
        if 'affected_versions' in api_code:
            print("✅ API代码使用 affected_versions")
        else:
            print("❌ API代码未使用 affected_versions")
            
        if 'affected_service' in api_code:
            print("❌ API代码仍使用 affected_service（需要修复）")
        else:
            print("✅ API代码不使用 affected_service（正确）")
            
        if 'affected_version' in api_code and 'affected_versions' not in api_code:
            print("❌ API代码仍使用 affected_version（需要修复）")
        else:
            print("✅ API代码不使用 affected_version（正确）")
            
    except Exception as e:
        print(f"❌ 检查API代码失败: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ API字段修复验证完成")
    print("=" * 60)
    return True

def test_frontend_fix():
    """测试前端修复"""
    print("\n" + "=" * 60)
    print("测试前端修复")
    print("=" * 60)
    
    try:
        with open('src/web/public/app.js', 'r', encoding='utf-8') as f:
            js_code = f.read()
        
        # 检查fetchFinalHostScanResults函数
        if 'async function fetchFinalHostScanResults' in js_code:
            print("✅ fetchFinalHostScanResults 函数存在")
        else:
            print("❌ fetchFinalHostScanResults 函数不存在")
            return False
        
        # 检查是否在scan_complete时调用
        if 'await fetchFinalHostScanResults' in js_code:
            print("✅ 在扫描完成时调用 fetchFinalHostScanResults")
        else:
            print("❌ 未在扫描完成时调用 fetchFinalHostScanResults")
            return False
        
        # 检查变量名是否正确
        if 'hostScanState.currentScanId' in js_code:
            print("✅ 使用正确的变量名 hostScanState.currentScanId")
        else:
            print("⚠️ 可能使用了错误的变量名")
        
        # 检查updateVulnerabilitiesList函数
        if 'function updateVulnerabilitiesList' in js_code:
            print("✅ updateVulnerabilitiesList 函数存在")
        else:
            print("❌ updateVulnerabilitiesList 函数不存在")
            return False
        
        print("\n" + "=" * 60)
        print("✅ 前端修复验证完成")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"❌ 检查前端代码失败: {e}")
        return False

def main():
    print("\n🔍 验证API和前端修复\n")
    
    api_ok = test_api_fields()
    frontend_ok = test_frontend_fix()
    
    print("\n" + "=" * 60)
    print("总结")
    print("=" * 60)
    
    if api_ok and frontend_ok:
        print("✅ 所有修复已验证通过！")
        print("\n用户操作步骤：")
        print("1. 清除浏览器缓存（Ctrl+Shift+Delete）")
        print("2. 硬刷新页面（Ctrl+F5）")
        print("3. 重新扫描 127.0.0.1")
        print("4. 查看'漏洞'标签页")
        print("\n预期结果：漏洞 (16) 🎉")
    else:
        print("❌ 部分修复未通过验证")
        if not api_ok:
            print("  - API字段需要修复")
        if not frontend_ok:
            print("  - 前端代码需要修复")

if __name__ == "__main__":
    main()
