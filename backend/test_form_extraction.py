"""
测试表单提取和SQL注入检测
"""
import asyncio
from playwright.async_api import async_playwright

async def test_form_extraction():
    """测试表单提取"""
    url = "http://testphp.vulnweb.com/"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        print(f"正在访问: {url}")
        await page.goto(url, wait_until='domcontentloaded', timeout=30000)
        await asyncio.sleep(3)
        
        # 提取表单
        forms = []
        form_elements = await page.query_selector_all('form')
        print(f"\n找到 {len(form_elements)} 个表单元素")
        
        for i, form in enumerate(form_elements):
            action = await form.get_attribute('action') or ''
            method = await form.get_attribute('method') or 'get'
            
            inputs = []
            input_elements = await form.query_selector_all('input, textarea, select')
            for inp in input_elements:
                name = await inp.get_attribute('name') or ''
                input_type = await inp.get_attribute('type') or 'text'
                inputs.append({'name': name, 'type': input_type})
            
            form_data = {
                'action': action,
                'method': method.upper(),
                'inputs': inputs
            }
            forms.append(form_data)
            
            print(f"\n表单 {i+1}:")
            print(f"  Action: {action}")
            print(f"  Method: {method}")
            print(f"  Inputs: {len(inputs)}")
            for inp in inputs:
                print(f"    - {inp['name']} ({inp['type']})")
        
        # 提取所有链接
        print(f"\n\n提取链接...")
        link_elements = await page.query_selector_all('a[href]')
        print(f"找到 {len(link_elements)} 个链接")
        
        # 查找带参数的链接
        param_links = []
        for link in link_elements:
            href = await link.get_attribute('href')
            if href and '?' in href and not href.startswith(('#', 'javascript:', 'mailto:')):
                param_links.append(href)
        
        print(f"\n带参数的链接 ({len(param_links)} 个):")
        for link in param_links[:10]:
            print(f"  - {link}")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_form_extraction())
