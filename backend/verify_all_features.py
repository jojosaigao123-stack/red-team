#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证所有功能是否正常工作
"""

import sys
import importlib

def check_module(module_name, description):
    """检查模块是否可以导入"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {description}: 模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ {description}: 模块导入失败 - {e}")
        return False
    except Exception as e:
        print(f"⚠️  {description}: 导入时出错 - {e}")
        return False

def main():
    print("=" * 60)
    print("🔍 验证所有功能模块")
    print("=" * 60)
    
    results = []
    
    # 检查SMB文件浏览器
    print("\n📂 SMB文件浏览器")
    results.append(check_module('smb_file_browser', 'SMB文件浏览器API'))
    
    # 检查Redis/MongoDB攻击
    print("\n🔥 NoSQL数据库攻击")
    results.append(check_module('redis_mongodb_api', 'Redis/MongoDB攻击API'))
    
    # 检查Redis利用
    print("\n💀 Redis利用工具")
    results.append(check_module('redis_exploit_api', 'Redis利用API (SSH/Crontab)'))
    
    # 检查主程序
    print("\n🚀 主程序")
    results.append(check_module('main', '主程序 (FastAPI)'))
    
    # 检查依赖库
    print("\n📦 依赖库")
    results.append(check_module('redis', 'redis-py'))
    results.append(check_module('pymongo', 'pymongo'))
    results.append(check_module('impacket', 'impacket'))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 验证结果")
    print("=" * 60)
    
    success_count = sum(results)
    total_count = len(results)
    
    print(f"✅ 成功: {success_count}/{total_count}")
    print(f"❌ 失败: {total_count - success_count}/{total_count}")
    
    if success_count == total_count:
        print("\n🎉 所有功能模块验证通过！")
        print("🚀 可以启动服务器: python main.py")
        return 0
    else:
        print("\n⚠️  部分功能模块验证失败")
        print("💡 请检查缺失的依赖库")
        return 1

if __name__ == '__main__':
    sys.exit(main())
