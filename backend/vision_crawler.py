"""
Vision-based Web Crawler
使用 Playwright 浏览器 + 视觉大模型模拟人类操作
"""

import asyncio
import aiohttp
import base64
import re
import json
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Set, Optional, AsyncGenerator, Tuple, Callable
from dataclasses import dataclass, field
from datetime import datetime
from playwright.async_api import async_playwright, Page, Browser, BrowserContext, ElementHandle


@dataclass
class ClickableElement:
    """可点击元素"""
    description: str
    x: int
    y: int
    width: int
    height: int
    element_type: str  # button, link, input, image, etc.
    text: str = ""
    confidence: float = 0.0


@dataclass
class CrawledPage:
    """爬取的页面信息"""
    url: str
    title: str = ""
    screenshot: bytes = b""
    screenshot_base64: str = ""
    html: str = ""
    forms: List[Dict] = field(default_factory=list)
    inputs: List[Dict] = field(default_factory=list)
    clickable_elements: List[ClickableElement] = field(default_factory=list)
    depth: int = 0


@dataclass
class ClickAction:
    """点击动作"""
    element: ClickableElement
    before_screenshot: str  # base64
    after_screenshot: str = ""  # base64
    success: bool = False
    new_url: str = ""
    description: str = ""


@dataclass
class ScanEvent:
    """扫描事件"""
    type: str
    data: Dict = field(default_factory=dict)


class VisionAnalyzer:
    """视觉大模型分析器"""
    
    def __init__(self, api_key: str, model: str = "qwen-vl-plus", base_url: str = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    async def analyze_screenshot(self, screenshot_base64: str, current_url: str) -> List[ClickableElement]:
        """分析截图，识别可点击元素"""
        prompt = """你是一个专业的Web页面分析师。请仔细分析这个网页截图，识别所有可以点击的元素。

请识别以下类型的可点击元素：
1. 按钮 (button) - 包括提交按钮、导航按钮等
2. 链接 (link) - 文字链接、图片链接
3. 输入框 (input) - 需要点击才能输入的区域
4. 菜单项 (menu) - 导航菜单、下拉菜单
5. 图标 (icon) - 可点击的图标
6. 卡片 (card) - 可点击的卡片区域
7. 标签页 (tab) - 标签切换

对于每个可点击元素，请提供：
- description: 元素的描述（中文）
- x: 元素中心点的X坐标（像素）
- y: 元素中心点的Y坐标（像素）
- width: 元素宽度（像素）
- height: 元素高度（像素）
- element_type: 元素类型（button/link/input/menu/icon/card/tab）
- text: 元素上的文字（如果有）
- confidence: 置信度（0-1）

请以JSON数组格式返回，格式如下：
```json
[
  {
    "description": "登录按钮",
    "x": 500,
    "y": 300,
    "width": 100,
    "height": 40,
    "element_type": "button",
    "text": "登录",
    "confidence": 0.95
  }
]
```

注意：
1. 坐标是相对于截图左上角的像素位置
2. 只返回确实可以点击的元素
3. 优先返回重要的导航元素和表单元素
4. 最多返回20个最重要的可点击元素
5. 只返回JSON，不要其他内容"""

        try:
            result = await self._call_vision_api(prompt, screenshot_base64)
            return self._parse_elements(result)
        except Exception as e:
            print(f"Vision analysis error: {e}")
            return []
    
    async def decide_next_action(self, screenshot_base64: str, elements: List[ClickableElement], 
                                  visited_elements: Set[str], goal: str = "探索网站功能") -> Optional[ClickableElement]:
        """决定下一步点击哪个元素"""
        if not elements:
            return None
        
        # 过滤已访问的元素
        unvisited = [e for e in elements if f"{e.x},{e.y}" not in visited_elements]
        if not unvisited:
            return None
        
        elements_info = json.dumps([{
            "index": i,
            "description": e.description,
            "type": e.element_type,
            "text": e.text,
            "position": f"({e.x}, {e.y})"
        } for i, e in enumerate(unvisited)], ensure_ascii=False, indent=2)
        
        prompt = f"""你是一个智能的网页探索助手。当前目标是：{goal}

以下是页面上可点击的元素列表：
{elements_info}

请选择最应该点击的元素索引（0开始），考虑以下因素：
1. 优先点击导航链接，探索更多页面
2. 优先点击表单相关元素，发现输入点
3. 避免点击退出、关闭等可能中断流程的按钮
4. 优先点击看起来会导向新页面的元素

只返回一个数字（元素索引），不要其他内容。"""

        try:
            result = await self._call_vision_api(prompt, screenshot_base64)
            index = int(result.strip())
            if 0 <= index < len(unvisited):
                return unvisited[index]
        except Exception as e:
            print(f"Decision error: {e}")
        
        # 默认返回第一个未访问的元素
        return unvisited[0] if unvisited else None
    
    async def _call_vision_api(self, prompt: str, image_base64: str) -> str:
        """调用视觉大模型API"""
        async with aiohttp.ClientSession() as session:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_base64}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 4000
            }
            
            async with session.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Vision API error: {response.status} - {error_text}")
                
                result = await response.json()
                return result['choices'][0]['message']['content']
    
    def _parse_elements(self, response: str) -> List[ClickableElement]:
        """解析视觉模型响应"""
        elements = []
        try:
            # 提取JSON部分
            json_match = re.search(r'\[[\s\S]*\]', response)
            if json_match:
                data = json.loads(json_match.group())
                for item in data:
                    elements.append(ClickableElement(
                        description=item.get('description', ''),
                        x=int(item.get('x', 0)),
                        y=int(item.get('y', 0)),
                        width=int(item.get('width', 50)),
                        height=int(item.get('height', 30)),
                        element_type=item.get('element_type', 'unknown'),
                        text=item.get('text', ''),
                        confidence=float(item.get('confidence', 0.5))
                    ))
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}")
        
        return elements


class VisionCrawler:
    """基于视觉的网页爬虫"""
    
    def __init__(self, target: str, api_key: str, config: Dict = None,
                 on_event: Callable[[ScanEvent], None] = None):
        self.target = target
        self.api_key = api_key
        self.config = config or {}
        self.on_event = on_event
        
        self.max_depth = self.config.get('maxDepth', 3)
        self.max_pages = self.config.get('maxPages', 100)
        self.max_actions_per_page = self.config.get('maxActionsPerPage', 10)
        
        self.vision = VisionAnalyzer(
            api_key=api_key,
            model=self.config.get('vision_model', 'qwen-vl-plus'),
            base_url=self.config.get('llm_base_url')
        )
        
        self.visited_urls: Set[str] = set()
        self.visited_elements: Set[str] = set()
        self.pages: List[CrawledPage] = []
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None
        self.stop_flag = False
        
        self.base_domain = urlparse(target).netloc
    
    def is_same_domain(self, url: str) -> bool:
        """检查URL是否属于同一域名"""
        parsed = urlparse(url)
        return parsed.netloc == self.base_domain or parsed.netloc == ""
    
    async def emit(self, event: ScanEvent):
        """发送事件"""
        if self.on_event:
            await self.on_event(event) if asyncio.iscoroutinefunction(self.on_event) else self.on_event(event)
    
    async def start_browser(self):
        """启动浏览器"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        self.page = await self.context.new_page()
    
    async def stop_browser(self):
        """关闭浏览器"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
    
    async def capture_screenshot(self) -> Tuple[bytes, str]:
        """截取页面截图"""
        screenshot = await self.page.screenshot(full_page=False)
        screenshot_base64 = base64.b64encode(screenshot).decode('utf-8')
        return screenshot, screenshot_base64
    
    async def crawl_page(self, url: str, depth: int = 0) -> Optional[CrawledPage]:
        """爬取单个页面"""
        if url in self.visited_urls or depth > self.max_depth:
            return None
        
        self.visited_urls.add(url)
        
        try:
            # 导航到页面
            await self.emit(ScanEvent(type="log", data={
                "level": "info",
                "message": f"正在访问: {url}"
            }))
            
            await self.page.goto(url, wait_until='networkidle', timeout=30000)
            await asyncio.sleep(2)  # 等待动态内容加载
            
            # 获取页面信息
            title = await self.page.title()
            html = await self.page.content()
            
            # 截图
            screenshot, screenshot_base64 = await self.capture_screenshot()
            
            # 发送截图事件
            await self.emit(ScanEvent(type="screenshot", data={
                "url": url,
                "screenshot": screenshot_base64,
                "title": title
            }))
            
            # 使用视觉模型分析可点击元素
            await self.emit(ScanEvent(type="log", data={
                "level": "info",
                "message": f"正在分析页面元素..."
            }))
            
            clickable_elements = await self.vision.analyze_screenshot(screenshot_base64, url)
            
            # 发送元素识别事件
            await self.emit(ScanEvent(type="elements_detected", data={
                "url": url,
                "elements": [
                    {
                        "description": e.description,
                        "x": e.x,
                        "y": e.y,
                        "width": e.width,
                        "height": e.height,
                        "type": e.element_type,
                        "text": e.text
                    } for e in clickable_elements
                ]
            }))
            
            # 提取表单
            forms = await self._extract_forms()
            
            page_data = CrawledPage(
                url=url,
                title=title,
                screenshot=screenshot,
                screenshot_base64=screenshot_base64,
                html=html[:50000],
                forms=forms,
                clickable_elements=clickable_elements,
                depth=depth
            )
            
            self.pages.append(page_data)
            
            # 发送页面爬取完成事件
            await self.emit(ScanEvent(type="page_crawled", data={
                "url": url,
                "title": title,
                "depth": depth,
                "elements_count": len(clickable_elements),
                "forms_count": len(forms),
                "screenshot": screenshot_base64
            }))
            
            return page_data
            
        except Exception as e:
            await self.emit(ScanEvent(type="error", data={
                "url": url,
                "error": str(e)
            }))
            return None
    
    async def _extract_forms(self) -> List[Dict]:
        """提取页面表单"""
        forms = []
        try:
            form_elements = await self.page.query_selector_all('form')
            for form in form_elements:
                action = await form.get_attribute('action') or ''
                method = await form.get_attribute('method') or 'get'
                
                inputs = []
                input_elements = await form.query_selector_all('input, textarea, select, button')
                for inp in input_elements:
                    name = await inp.get_attribute('name') or ''
                    input_id = await inp.get_attribute('id') or ''
                    if not name:
                        name = input_id or ''
                    input_type = await inp.get_attribute('type') or 'text'
                    placeholder = await inp.get_attribute('placeholder') or ''
                    aria_label = await inp.get_attribute('aria-label') or ''
                    value = await inp.get_attribute('value') or ''
                    text = ''
                    try:
                        text = await inp.inner_text() or ''
                    except Exception:
                        text = ''
                    inputs.append({
                        'name': name,
                        'type': input_type,
                        'id': input_id,
                        'placeholder': placeholder,
                        'aria_label': aria_label,
                        'value': value,
                        'text': text,
                    })
                
                forms.append({
                    'action': action,
                    'method': method.upper(),
                    'inputs': inputs,
                    'page_url': self.page.url,
                })
        except Exception as e:
            print(f"Form extraction error: {e}")
        
        return forms
    
    async def click_element(self, element: ClickableElement) -> ClickAction:
        """点击元素"""
        action = ClickAction(
            element=element,
            before_screenshot="",
            description=f"点击 {element.description}"
        )
        
        try:
            # 截取点击前的截图
            _, before_screenshot = await self.capture_screenshot()
            action.before_screenshot = before_screenshot
            
            # 发送即将点击事件
            await self.emit(ScanEvent(type="click_start", data={
                "element": {
                    "description": element.description,
                    "x": element.x,
                    "y": element.y,
                    "type": element.element_type
                },
                "screenshot": before_screenshot
            }))
            
            # 记录点击前的URL
            before_url = self.page.url
            
            # 执行点击
            await self.page.mouse.click(element.x, element.y)
            
            # 等待页面响应
            await asyncio.sleep(2)
            
            # 截取点击后的截图
            _, after_screenshot = await self.capture_screenshot()
            action.after_screenshot = after_screenshot
            action.new_url = self.page.url
            action.success = True
            
            # 发送点击完成事件
            await self.emit(ScanEvent(type="click_complete", data={
                "element": {
                    "description": element.description,
                    "x": element.x,
                    "y": element.y,
                    "type": element.element_type
                },
                "before_url": before_url,
                "after_url": action.new_url,
                "url_changed": before_url != action.new_url,
                "screenshot": after_screenshot,
                "success": True
            }))
            
            # 标记元素已访问
            self.visited_elements.add(f"{element.x},{element.y}")
            
        except Exception as e:
            action.success = False
            action.description = f"点击失败: {str(e)}"
            
            await self.emit(ScanEvent(type="click_complete", data={
                "element": {
                    "description": element.description,
                    "x": element.x,
                    "y": element.y,
                    "type": element.element_type
                },
                "success": False,
                "error": str(e)
            }))
        
        return action
    
    async def explore_page(self, page_data: CrawledPage) -> List[str]:
        """探索页面，点击元素发现新页面"""
        new_urls = []
        actions_count = 0
        
        while actions_count < self.max_actions_per_page and not self.stop_flag:
            # 决定下一步点击哪个元素
            next_element = await self.vision.decide_next_action(
                page_data.screenshot_base64,
                page_data.clickable_elements,
                self.visited_elements
            )
            
            if not next_element:
                break
            
            # 执行点击
            action = await self.click_element(next_element)
            actions_count += 1
            
            if action.success and action.new_url != page_data.url:
                # 发现新页面
                if self.is_same_domain(action.new_url) and action.new_url not in self.visited_urls:
                    new_urls.append(action.new_url)
                    await self.emit(ScanEvent(type="page_discovered", data={
                        "url": action.new_url,
                        "from_url": page_data.url,
                        "via_element": next_element.description
                    }))
                
                # 返回原页面继续探索
                try:
                    await self.page.goto(page_data.url, wait_until='networkidle', timeout=30000)
                    await asyncio.sleep(1)
                    # 更新截图
                    _, page_data.screenshot_base64 = await self.capture_screenshot()
                except:
                    break
        
        return new_urls
    
    async def crawl(self) -> AsyncGenerator[ScanEvent, None]:
        """执行爬取"""
        try:
            await self.start_browser()
            
            # 爬取队列
            queue = [(self.target, 0)]  # (url, depth)
            
            while queue and len(self.pages) < self.max_pages and not self.stop_flag:
                url, depth = queue.pop(0)
                
                if url in self.visited_urls:
                    continue
                
                # 发送进度
                yield ScanEvent(type="progress", data={
                    "phase": "crawling",
                    "pages_crawled": len(self.pages),
                    "pages_discovered": len(self.visited_urls) + len(queue),
                    "current_url": url,
                    "current_depth": depth
                })
                
                # 爬取页面
                page_data = await self.crawl_page(url, depth)
                
                if page_data and depth < self.max_depth:
                    # 探索页面，发现新链接
                    new_urls = await self.explore_page(page_data)
                    
                    for new_url in new_urls:
                        if new_url not in self.visited_urls:
                            queue.append((new_url, depth + 1))
            
            yield ScanEvent(type="crawl_complete", data={
                "total_pages": len(self.pages),
                "total_urls": len(self.visited_urls)
            })
            
        finally:
            await self.stop_browser()
    
    def stop(self):
        """停止爬取"""
        self.stop_flag = True
