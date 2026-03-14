#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
查找Clash配置文件位置
"""

import os
import glob

def find_clash_config():
    """查找Clash配置文件"""
    print("=" * 60)
    print("查找Clash配置文件")
    print("=" * 60)
    
    # 常见的Clash配置文件位置
    possible_paths = [
        os.path.expanduser("~/.config/clash"),
        os.path.expanduser("~/.config/clash-verge"),
        os.path.expanduser("~/AppData/Roaming/clash-verge"),
        os.path.expanduser("~/AppData/Local/clash-verge"),
        os.path.expanduser("~/.clash"),
        "C:/Users/*/AppData/Roaming/clash-verge",
        "C:/Users/*/AppData/Local/clash-verge",
    ]
    
    found_configs = []
    
    for path_pattern in possible_paths:
        # 展开通配符
        if '*' in path_pattern:
            paths = glob.glob(path_pattern)
        else:
            paths = [path_pattern]
        
        for path in paths:
            if os.path.exists(path):
                print(f"\n[+] 找到目录: {path}")
                
                # 查找YAML配置文件
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if file.endswith(('.yaml', '.yml')):
                            full_path = os.path.join(root, file)
                            found_configs.append(full_path)
                            print(f"    配置文件: {full_path}")
    
    if found_configs:
        print("\n" + "=" * 60)
        print("找到的配置文件:")
        print("=" * 60)
        for i, config in enumerate(found_configs, 1):
            print(f"{i}. {config}")
        
        print("\n" + "=" * 60)
        print("下一步操作:")
        print("=" * 60)
        print("\n1. 用记事本或其他编辑器打开配置文件")
        print("2. 找到 'rules:' 部分")
        print("3. 在最前面添加:")
        print("   - IP-CIDR,10.10.0.0/16,DIRECT")
        print("   - IP-CIDR,10.129.0.0/16,DIRECT")
        print("4. 保存文件")
        print("5. 重启Clash Verge")
        
        return found_configs
    else:
        print("\n[-] 未找到Clash配置文件")
        print("\n可能的原因:")
        print("1. Clash安装在非标准位置")
        print("2. 使用的是订阅配置（自动下载）")
        
        print("\n手动查找方法:")
        print("1. 打开Clash Verge")
        print("2. 点击'设置'")
        print("3. 查找'配置文件目录'或'Home Directory'")
        print("4. 在那个目录下找.yaml或.yml文件")
        
        return []

if __name__ == "__main__":
    find_clash_config()
