"""
测试 Stealth 功能
访问反爬虫检测网站，验证是否被识别为机器人
"""

import asyncio
from playwright.async_api import async_playwright

# 尝试导入 Stealth
try:
    from playwright_stealth.stealth import Stealth
    STEALTH_AVAILABLE = True
    print("✓ playwright-stealth 已安装")
except ImportError:
    STEALTH_AVAILABLE = False
    print("✗ playwright-stealth 未安装")
    print("  运行: pip install playwright-stealth")


async def test_bot_detection(use_stealth: bool = True):
    """测试机器人检测"""
    print(f"\n{'='*60}")
    print(f"测试模式: {'Stealth 启用' if use_stealth else '普通模式'}")
    print(f"{'='*60}\n")
    
    async with async_playwright() as p:
        # 启动浏览器
        browser = await p.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        )
        
        page = await context.new_page()
        
        # 应用 Stealth（如果启用）
        if use_stealth and STEALTH_AVAILABLE:
            stealth_obj = Stealth()
            stealth_obj.apply_stealth(page)
            print("[Stealth] 已应用 Stealth 插件")
        
        # 注入额外的反检测脚本
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            window.chrome = {
                runtime: {},
                loadTimes: function() {},
                csi: function() {},
                app: {}
            };
        """)
        
        # 测试网站列表
        test_sites = [
            {
                'name': 'Sannysoft Bot Detector',
                'url': 'https://bot.sannysoft.com/',
                'checks': [
                    ('navigator.webdriver', 'false'),
                    ('Chrome', 'present'),
                    ('Permissions', 'consistent'),
                ]
            },
            {
                'name': 'Are You Headless',
                'url': 'https://arh.antoinevastel.com/bots/areyouheadless',
                'checks': [
                    ('You are', 'not'),
                ]
            },
        ]
        
        for site in test_sites:
            print(f"\n测试网站: {site['name']}")
            print(f"URL: {site['url']}")
            
            try:
                # 访问网站
                await page.goto(site['url'], wait_until='networkidle', timeout=30000)
                await asyncio.sleep(3)
                
                # 获取页面内容
                content = await page.content()
                
                # 检查结果
                print("检测结果:")
                for check_name, expected in site['checks']:
                    if expected.lower() in content.lower():
                        print(f"  ✓ {check_name}: 通过")
                    else:
                        print(f"  ✗ {check_name}: 未通过")
                
                # 截图
                screenshot_path = f"test_stealth_{'with' if use_stealth else 'without'}_{site['name'].replace(' ', '_')}.png"
                await page.screenshot(path=screenshot_path)
                print(f"  截图已保存: {screenshot_path}")
                
            except Exception as e:
                print(f"  ✗ 访问失败: {e}")
        
        await browser.close()
    
    print(f"\n{'='*60}\n")


async def test_webdriver_detection():
    """测试 webdriver 检测"""
    print("\n" + "="*60)
    print("测试 navigator.webdriver 检测")
    print("="*60 + "\n")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # 测试 1: 不隐藏 webdriver
        print("测试 1: 不隐藏 webdriver")
        page1 = await browser.new_page()
        result1 = await page1.evaluate('navigator.webdriver')
        print(f"  navigator.webdriver = {result1}")
        print(f"  结果: {'✗ 被检测到' if result1 else '✓ 未被检测到'}")
        await page1.close()
        
        # 测试 2: 隐藏 webdriver
        print("\n测试 2: 隐藏 webdriver")
        page2 = await browser.new_page()
        await page2.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        result2 = await page2.evaluate('navigator.webdriver')
        print(f"  navigator.webdriver = {result2}")
        print(f"  结果: {'✗ 被检测到' if result2 else '✓ 未被检测到'}")
        await page2.close()
        
        # 测试 3: 使用 Stealth
        if STEALTH_AVAILABLE:
            print("\n测试 3: 使用 Stealth 插件")
            page3 = await browser.new_page()
            stealth_obj = Stealth()
            stealth_obj.apply_stealth(page3)
            result3 = await page3.evaluate('navigator.webdriver')
            print(f"  navigator.webdriver = {result3}")
            print(f"  结果: {'✗ 被检测到' if result3 else '✓ 未被检测到'}")
            
            # 检查其他属性
            chrome_check = await page3.evaluate('typeof window.chrome')
            plugins_check = await page3.evaluate('navigator.plugins.length')
            print(f"  window.chrome = {chrome_check}")
            print(f"  navigator.plugins.length = {plugins_check}")
            await page3.close()
        
        await browser.close()
    
    print("\n" + "="*60 + "\n")


async def main():
    """主函数"""
    print("\n" + "="*60)
    print("Playwright Stealth 功能测试")
    print("="*60)
    
    # 测试 1: webdriver 检测
    await test_webdriver_detection()
    
    # 测试 2: 在线机器人检测（需要网络）
    try:
        print("正在测试在线机器人检测网站...")
        print("注意: 需要网络连接\n")
        
        # 不使用 Stealth
        await test_bot_detection(use_stealth=False)
        
        # 使用 Stealth
        if STEALTH_AVAILABLE:
            await test_bot_detection(use_stealth=True)
        else:
            print("\n跳过 Stealth 测试（未安装 playwright-stealth）")
            print("运行以下命令安装:")
            print("  pip install playwright-stealth")
    
    except Exception as e:
        print(f"在线测试失败: {e}")
        print("可能是网络问题，跳过在线测试")
    
    print("\n" + "="*60)
    print("测试完成!")
    print("="*60)
    
    if not STEALTH_AVAILABLE:
        print("\n建议安装 playwright-stealth 以获得更好的反检测效果:")
        print("  cd backend")
        print("  python install_stealth.py")


if __name__ == '__main__':
    asyncio.run(main())
