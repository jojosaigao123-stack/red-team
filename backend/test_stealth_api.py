"""
测试 playwright-stealth 的正确 API 用法
"""

import asyncio

print("检查 playwright-stealth API...")

try:
    from playwright_stealth import stealth_async, stealth_sync
    print("✓ 找到 stealth_async 和 stealth_sync 函数")
    HAS_FUNCTIONS = True
except ImportError:
    print("✗ 未找到 stealth_async/stealth_sync 函数")
    HAS_FUNCTIONS = False

try:
    from playwright_stealth.stealth import Stealth
    print("✓ 找到 Stealth 类")
    
    # 检查 Stealth 类的方法
    stealth_obj = Stealth()
    methods = [m for m in dir(stealth_obj) if not m.startswith('_')]
    print(f"  可用方法: {', '.join(methods)}")
    HAS_CLASS = True
except ImportError as e:
    print(f"✗ 未找到 Stealth 类: {e}")
    HAS_CLASS = False

# 测试实际用法
async def test_usage():
    from playwright.async_api import async_playwright
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print("\n测试不同的 API 用法:")
        
        # 方法 1: 使用 stealth_async 函数
        if HAS_FUNCTIONS:
            try:
                from playwright_stealth import stealth_async
                await stealth_async(page)
                print("✓ 方法 1: stealth_async(page) - 成功")
            except Exception as e:
                print(f"✗ 方法 1: stealth_async(page) - 失败: {e}")
        
        # 方法 2: 使用 Stealth 类
        if HAS_CLASS:
            try:
                from playwright_stealth.stealth import Stealth
                stealth_obj = Stealth()
                
                # 尝试不同的方法名
                if hasattr(stealth_obj, 'apply_stealth_async'):
                    await stealth_obj.apply_stealth_async(page)
                    print("✓ 方法 2a: Stealth().apply_stealth_async(page) - 成功")
                elif hasattr(stealth_obj, 'apply_stealth_sync'):
                    stealth_obj.apply_stealth_sync(page)
                    print("✓ 方法 2b: Stealth().apply_stealth_sync(page) - 成功")
                elif hasattr(stealth_obj, 'apply_stealth'):
                    stealth_obj.apply_stealth(page)
                    print("✓ 方法 2c: Stealth().apply_stealth(page) - 成功")
                else:
                    print("✗ 方法 2: Stealth 类没有找到合适的方法")
            except Exception as e:
                print(f"✗ 方法 2: Stealth 类 - 失败: {e}")
        
        # 测试 webdriver 是否被隐藏
        webdriver_value = await page.evaluate('navigator.webdriver')
        print(f"\n验证结果:")
        print(f"  navigator.webdriver = {webdriver_value}")
        if webdriver_value is None or webdriver_value is False:
            print("  ✓ webdriver 已成功隐藏")
        else:
            print("  ✗ webdriver 未被隐藏")
        
        await browser.close()

if __name__ == '__main__':
    print("\n" + "="*60)
    asyncio.run(test_usage())
    print("="*60)
