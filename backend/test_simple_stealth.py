"""
简单的 Stealth 测试
"""

import asyncio
from playwright.async_api import async_playwright
from playwright_stealth.stealth import Stealth

async def test():
    print("测试 Playwright Stealth...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # 应用 Stealth
        stealth = Stealth()
        stealth.apply_stealth(page)
        
        # 测试 navigator.webdriver
        result = await page.evaluate('navigator.webdriver')
        print(f"navigator.webdriver = {result}")
        
        if result is None or result is False:
            print("✓ Stealth 工作正常！webdriver 已隐藏")
        else:
            print("✗ Stealth 未生效")
        
        # 测试 chrome 对象
        chrome_result = await page.evaluate('typeof window.chrome')
        print(f"typeof window.chrome = {chrome_result}")
        
        if chrome_result == 'object':
            print("✓ Chrome 对象存在")
        else:
            print("✗ Chrome 对象不存在")
        
        await browser.close()
    
    print("\n测试完成！")

if __name__ == '__main__':
    asyncio.run(test())
