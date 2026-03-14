#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试主机存活检测修复
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from host_scanner.utils import check_host_alive


async def test_htb_host():
    """测试HTB靶机"""
    target = "10.129.98.72"
    
    print("=" * 80)
    print("测试主机存活检测修复")
    print("=" * 80)
    print()
    
    print(f"目标: {target}")
    print()
    
    print("[*] 测试主机存活检测...")
    is_alive = await check_host_alive(target, timeout=3)
    
    print()
    print("=" * 80)
    print("测试结果")
    print("=" * 80)
    print()
    
    if is_alive:
        print(f"✅ 主机判定为: 在线")
        print()
        print("说明:")
        print("  - 修复成功！")
        print("  - 即使常见端口都关闭，也会判定为在线")
        print("  - 这样Web页面扫描就不会显示'主机离线'了")
        print()
        print("下一步:")
        print("  1. 在Web页面重新扫描HTB靶机")
        print("  2. 应该不再显示'主机离线'")
        print("  3. 会继续进行端口扫描")
    else:
        print(f"❌ 主机判定为: 离线")
        print()
        print("说明:")
        print("  - 修复可能没有生效")
        print("  - 请检查代码是否正确修改")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    try:
        asyncio.run(test_htb_host())
    except KeyboardInterrupt:
        print("\n\n[*] 用户中断")
    except Exception as e:
        print(f"\n[-] 错误: {e}")
        import traceback
        traceback.print_exc()
