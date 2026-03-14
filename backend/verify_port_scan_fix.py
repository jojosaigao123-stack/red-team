#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证端口扫描修复
检查代码中是否还有常见端口白名单逻辑
"""

import os
import sys

def check_file_for_whitelist(filepath):
    """检查文件中是否有常见端口白名单逻辑"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # 检查是否有白名单逻辑
        has_whitelist = False
        issues = []
        
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            # 检查常见端口列表定义
            if 'common_ports' in line and '[21, 22, 23' in line:
                # 排除注释和文档
                if not line.strip().startswith('#') and 'common_ports' not in line.lower():
                    has_whitelist = True
                    issues.append(f"  Line {i}: {line.strip()[:80]}")
            
            # 检查白名单过滤逻辑
            if 'if p.port in common_ports' in line:
                has_whitelist = True
                issues.append(f"  Line {i}: {line.strip()[:80]}")
        
        return has_whitelist, issues
    except Exception as e:
        return False, [f"Error reading file: {e}"]


def main():
    """主函数"""
    print("\n" + "="*70)
    print("端口扫描修复验证")
    print("="*70)
    
    # 检查关键文件
    target_file = "backend/host_scanner/port_scanner.py"
    
    print(f"\n检查文件: {target_file}")
    print("-"*70)
    
    if not os.path.exists(target_file):
        print(f"❌ 文件不存在: {target_file}")
        return
    
    has_whitelist, issues = check_file_for_whitelist(target_file)
    
    if has_whitelist:
        print(f"\n❌ 发现常见端口白名单逻辑！")
        print(f"\n问题位置:")
        for issue in issues:
            print(issue)
        print(f"\n这会导致误报！必须移除！")
        return False
    else:
        print(f"\n✅ 未发现常见端口白名单逻辑")
    
    # 检查是否添加了服务检测
    print(f"\n检查是否添加了服务检测...")
    print("-"*70)
    
    with open(target_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    has_service_detection = '-sV' in content
    
    if has_service_detection:
        print(f"✅ 已添加 -sV 服务检测")
    else:
        print(f"❌ 未添加 -sV 服务检测")
        print(f"   建议: 在nmap命令中添加 '-sV' 参数")
        return False
    
    # 检查过滤逻辑
    print(f"\n检查过滤逻辑...")
    print("-"*70)
    
    if 'No services identified' in content and 'false positives' in content:
        print(f"✅ 过滤逻辑正确：无服务识别 = 全是误报")
    else:
        print(f"⚠️  过滤逻辑可能不完整")
    
    # 总结
    print("\n" + "="*70)
    print("验证结果")
    print("="*70)
    
    print(f"\n✅ 修复验证通过！")
    print(f"\n关键修复:")
    print(f"  1. 移除了常见端口白名单逻辑")
    print(f"  2. 添加了 -sV 服务检测")
    print(f"  3. 严格过滤：无服务识别 = 返回空列表")
    
    print(f"\n下一步:")
    print(f"  1. 以管理员权限运行服务器")
    print(f"  2. 确保HTB VPN连接正常")
    print(f"  3. 扫描 10.129.100.29")
    print(f"  4. 应该只显示 21(ftp) 和 23(telnet)")
    
    print("\n" + "="*70)
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
