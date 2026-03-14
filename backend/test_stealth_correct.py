"""
测试 playwright-stealth 的正确用法
"""

import asyncio
from playwright.async_api import async_playwright
from playwright_stealth.stealth import Stealth

async def test_stealth():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # 测试 1: 不使用 Stealth
        print("\n测试 1: 不使用 Stealth")
        page1 = await browser.new_page()
        webdriver1 = await page1.evaluate('navigator.webdriver')
        print(f"  navigator.webdriver = {webdriver1}")
        await page1.close()
        
        # 测试 2: 使用 Stealth (apply_stealth_async)
        print("\n测试 2: 使用 Stealth.apply_stealth_async()")
        context2 = await browser.new_context()
        page2 = await context2.new_page()
        
        stealth = Stealth()
        await stealth.apply_stealth_async(page2)
        
        webdriver2 = await page2.evaluate('navigator.webdriver')
        chrome2 = await page2.evaluate('typeof window.chrome')
        plugins2 = await page2.evaluate('navigator.plugins.length')
        
        print(f"  navigator.webdriver = {webdriver2}")
        print(f"  typeof window.chrome = {chrome2}")
        print(f"  navigator.plugins.length = {plugins2}")
        
        await context2.close()
        
        # 测试 3: 在 context 上使用 Stealth
        print("\n测试 3: 在 context 上使用 Stealth")
        context3 = await browser.new_context()
        
        # 尝试在 context 上应用
        stealth3 = Stealth()
        try:
            await stealth3.apply_stealth_async(context3)
            print("  ✓ 在 context 上应用成功")
        except Exception as e:
            print(f"  ✗ 在 context 上应用失败: {e}")
        
        page3 = await context3.new_page()
        webdriver3 = await page3.evaluate('navigator.webdriver')
        print(f"  navigator.webdriver = {webdriver3}")
        
        await context3.close()
        
        await browser.close()

if __name__ == '__main__':
    print("="*60)
    print("测试 playwright-stealth 正确用法")
    print("="*60)
    asyncio.run(test_stealth())
    print("="*60)
