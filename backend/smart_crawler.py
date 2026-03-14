# -*- coding: utf-8 -*-
"""
AI增强的智能爬虫
使用大模型进行页面价值评估、去重和智能决策
"""

import asyncio
import aiohttp
import hashlib
import re
from typing import List, Dict, Set, Optional
from dataclasses import dataclass, field
from urllib.parse import urlparse, urljoin
from collections import defaultdict


@dataclass
class PageAnalysis:
    """页面分析结果"""
    url: str
    value_score: float  # 0-1，页面价值分数
    page_type: str  # 页面类型：login, form, api, content, list, detail等
    is_duplicate: bool  # 是否重复
    duplicate_reason: str  # 重复原因
    should_crawl: bool  # 是否应该爬取
    priority: int  # 优先级 1-5
    features: Dict = field(default_factory=dict)  # 页面特征


class SmartCrawlerAI:
    """智能爬虫AI决策引擎"""
    
    def __init__(self, api_key: str, model: str = "qwen-plus", base_url: str = None, use_ai_evaluation: bool = False):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1"
        self.use_ai_evaluation = use_ai_evaluation  # 是否使用AI评估
        
        # 页面特征缓存
        self.page_signatures: Dict[str, str] = {}  # URL -> 签名
        self.page_types: Dict[str, str] = {}  # URL -> 页面类型
        self.crawled_patterns: Set[str] = set()  # 已爬取的URL模式
        
        # 统计信息
        self.stats = {
            'total_analyzed': 0,
            'duplicates_found': 0,
            'low_value_skipped': 0,
            'high_value_crawled': 0,
        }
    
    async def analyze_page_value(self, url: str, html: str, title: str) -> PageAnalysis:
        """
        使用AI分析页面价值
        """
        self.stats['total_analyzed'] += 1
        
        # 1. 快速特征提取
        features = self._extract_features(url, html, title)
        
        # 2. 检查是否重复
        is_dup, dup_reason = self._check_duplicate(url, html, features)
        if is_dup:
            self.stats['duplicates_found'] += 1
            return PageAnalysis(
                url=url,
                value_score=0.1,
                page_type=features['page_type'],
                is_duplicate=True,
                duplicate_reason=dup_reason,
                should_crawl=False,
                priority=1,
                features=features
            )
        
        # 3. 使用AI评估页面价值（如果启用）或使用规则评估
        if hasattr(self, 'use_ai_evaluation') and self.use_ai_evaluation:
            value_score, page_type, priority = await self._ai_evaluate_page(url, html, title, features)
        else:
            # 直接使用规则评估，不调用AI
            value_score, page_type, priority = self._rule_based_evaluation(features)
        
        # 4. 决定是否爬取
        should_crawl = value_score >= 0.3 and not is_dup
        
        if should_crawl:
            self.stats['high_value_crawled'] += 1
            # 记录页面签名
            self.page_signatures[url] = self._generate_signature(html)
            self.page_types[url] = page_type
            self._record_url_pattern(url)
        else:
            self.stats['low_value_skipped'] += 1
        
        return PageAnalysis(
            url=url,
            value_score=value_score,
            page_type=page_type,
            is_duplicate=is_dup,
            duplicate_reason=dup_reason,
            should_crawl=should_crawl,
            priority=priority,
            features=features
        )
    
    def _extract_features(self, url: str, html: str, title: str) -> Dict:
        """快速提取页面特征"""
        features = {
            'url_length': len(url),
            'html_length': len(html),
            'title': title,
            'has_form': '<form' in html.lower(),
            'has_input': '<input' in html.lower(),
            'has_login': any(word in html.lower() for word in ['login', '登录', 'signin', 'sign in']),
            'has_register': any(word in html.lower() for word in ['register', '注册', 'signup', 'sign up']),
            'has_api': '/api/' in url.lower() or 'api.' in url.lower(),
            'has_admin': '/admin' in url.lower() or 'admin.' in url.lower(),
            'has_upload': 'upload' in html.lower() or 'file' in html.lower(),
            'form_count': html.lower().count('<form'),
            'input_count': html.lower().count('<input'),
            'link_count': html.lower().count('<a '),
            'script_count': html.lower().count('<script'),
            'has_pagination': any(word in html.lower() for word in ['page=', 'p=', '下一页', 'next', 'prev']),
            'is_list_page': any(word in url.lower() for word in ['list', 'index', 'category', 'tag']),
            'is_detail_page': any(word in url.lower() for word in ['detail', 'article', 'post', 'id=']),
            'url_params': len(urlparse(url).query.split('&')) if urlparse(url).query else 0,
        }
        
        # 推断页面类型
        if features['has_login']:
            features['page_type'] = 'login'
        elif features['has_register']:
            features['page_type'] = 'register'
        elif features['has_admin']:
            features['page_type'] = 'admin'
        elif features['has_api']:
            features['page_type'] = 'api'
        elif features['has_upload']:
            features['page_type'] = 'upload'
        elif features['has_form'] and features['form_count'] >= 2:
            features['page_type'] = 'form'
        elif features['is_detail_page']:
            features['page_type'] = 'detail'
        elif features['is_list_page']:
            features['page_type'] = 'list'
        else:
            features['page_type'] = 'content'
        
        return features
    
    def _generate_signature(self, html: str) -> str:
        """生成页面签名（用于去重）"""
        # 移除动态内容
        cleaned = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
        cleaned = re.sub(r'<style[^>]*>.*?</style>', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'<!--.*?-->', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # 提取结构特征
        structure = re.findall(r'<(div|form|input|button|a)[^>]*>', cleaned)
        structure_str = ''.join(structure[:100])  # 只取前100个标签
        
        return hashlib.md5(structure_str.encode()).hexdigest()
    
    def _check_duplicate(self, url: str, html: str, features: Dict) -> tuple[bool, str]:
        """检查页面是否重复"""
        # 1. URL模式重复检查
        url_pattern = self._get_url_pattern(url)
        if url_pattern in self.crawled_patterns:
            # 检查是否是分页
            if features['has_pagination'] and features['url_params'] > 0:
                # 允许少量分页
                similar_count = sum(1 for p in self.crawled_patterns if p.startswith(url_pattern.split('?')[0]))
                if similar_count > 3:  # 最多爬3页
                    return True, f"分页重复（已爬取{similar_count}页）"
            else:
                return True, "URL模式重复"
        
        # 2. 内容签名重复检查
        signature = self._generate_signature(html)
        for existing_url, existing_sig in self.page_signatures.items():
            if signature == existing_sig:
                return True, f"内容与 {existing_url} 重复"
        
        # 3. 列表页重复检查
        if features['page_type'] == 'list':
            similar_lists = sum(1 for url, ptype in self.page_types.items() if ptype == 'list')
            if similar_lists > 5:  # 最多爬5个列表页
                return True, f"列表页过多（已有{similar_lists}个）"
        
        # 4. 详情页重复检查
        if features['page_type'] == 'detail':
            similar_details = sum(1 for url, ptype in self.page_types.items() if ptype == 'detail')
            if similar_details > 10:  # 最多爬10个详情页
                return True, f"详情页过多（已有{similar_details}个）"
        
        return False, ""
    
    def _get_url_pattern(self, url: str) -> str:
        """提取URL模式"""
        parsed = urlparse(url)
        path = parsed.path
        
        # 替换数字为占位符
        path = re.sub(r'/\d+', '/{id}', path)
        path = re.sub(r'=\d+', '={id}', path)
        
        # 替换UUID/hash为占位符
        path = re.sub(r'/[a-f0-9]{32}', '/{hash}', path)
        path = re.sub(r'/[a-f0-9-]{36}', '/{uuid}', path)
        
        return f"{parsed.netloc}{path}"
    
    def _record_url_pattern(self, url: str):
        """记录URL模式"""
        pattern = self._get_url_pattern(url)
        self.crawled_patterns.add(pattern)
    
    async def _ai_evaluate_page(self, url: str, html: str, title: str, features: Dict) -> tuple[float, str, int]:
        """
        使用AI评估页面价值
        返回: (价值分数, 页面类型, 优先级)
        """
        # 构建简化的页面摘要
        html_preview = html[:2000]  # 只取前2000字符
        
        prompt = f"""你是一个Web安全扫描专家。请分析这个页面的价值和类型。

URL: {url}
标题: {title}

页面特征:
- 表单数量: {features['form_count']}
- 输入框数量: {features['input_count']}
- 链接数量: {features['link_count']}
- 有登录: {features['has_login']}
- 有注册: {features['has_register']}
- 有管理后台: {features['has_admin']}
- 有文件上传: {features['has_upload']}
- 有API: {features['has_api']}

HTML预览:
{html_preview}

请评估:
1. 页面价值分数 (0-1)：
   - 1.0: 极高价值（登录页、管理后台、文件上传、API接口）
   - 0.8: 高价值（包含多个表单、重要功能页面）
   - 0.5: 中等价值（普通功能页面）
   - 0.3: 低价值（静态内容页）
   - 0.1: 极低价值（重复页面、无用页面）

2. 页面类型：login, register, admin, upload, api, form, list, detail, content

3. 爬取优先级 (1-5)：
   - 5: 最高优先级（登录、管理后台）
   - 4: 高优先级（文件上传、API）
   - 3: 中等优先级（表单页面）
   - 2: 低优先级（列表页）
   - 1: 最低优先级（详情页、静态页）

请以JSON格式返回：
{{"value_score": 0.8, "page_type": "login", "priority": 5, "reason": "这是登录页面，包含用户名和密码输入框"}}

只返回JSON，不要其他内容。"""

        try:
            result = await self._call_llm(prompt)
            data = self._parse_json_response(result)
            
            return (
                float(data.get('value_score', 0.5)),
                str(data.get('page_type', features['page_type'])),
                int(data.get('priority', 3))
            )
        except Exception as e:
            print(f"AI evaluation error: {e}")
            # 降级到基于规则的评估
            return self._rule_based_evaluation(features)
    
    def _rule_based_evaluation(self, features: Dict) -> tuple[float, str, int]:
        """基于规则的页面评估（AI失败时的降级方案）"""
        page_type = features['page_type']
        
        # 价值分数规则
        if page_type == 'login':
            return 1.0, page_type, 5
        elif page_type == 'admin':
            return 1.0, page_type, 5
        elif page_type == 'upload':
            return 0.9, page_type, 4
        elif page_type == 'api':
            return 0.9, page_type, 4
        elif page_type == 'register':
            return 0.8, page_type, 4
        elif page_type == 'form':
            return 0.7, page_type, 3
        elif page_type == 'list':
            return 0.4, page_type, 2
        elif page_type == 'detail':
            return 0.3, page_type, 1
        else:
            return 0.5, page_type, 2
    
    async def _call_llm(self, prompt: str) -> str:
        """调用大模型API"""
        async with aiohttp.ClientSession() as session:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个Web安全专家，擅长分析网页价值和类型。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 500
            }
            
            async with session.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status != 200:
                    raise Exception(f"LLM API error: {response.status}")
                
                result = await response.json()
                return result['choices'][0]['message']['content']
    
    def _parse_json_response(self, response: str) -> Dict:
        """解析JSON响应"""
        import json
        
        # 提取JSON
        json_match = re.search(r'\{[^{}]*\}', response)
        if json_match:
            return json.loads(json_match.group())
        
        raise Exception("No JSON found in response")
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            **self.stats,
            'efficiency': (
                self.stats['high_value_crawled'] / self.stats['total_analyzed']
                if self.stats['total_analyzed'] > 0 else 0
            )
        }


class SmartCrawlerOptimizer:
    """智能爬虫优化器 - 集成到现有爬虫"""
    
    def __init__(self, api_key: str, config: Dict = None):
        config = config or {}
        self.ai = SmartCrawlerAI(
            api_key=api_key,
            model=config.get('llm_model', 'qwen-plus'),
            base_url=config.get('llm_base_url'),
            use_ai_evaluation=config.get('use_ai_evaluation', False)  # 传递配置
        )
        self.enabled = True
    
    async def should_crawl_page(self, url: str, html: str, title: str) -> tuple[bool, PageAnalysis]:
        """
        判断是否应该爬取这个页面
        返回: (是否爬取, 分析结果)
        """
        if not self.enabled:
            return True, None
        
        analysis = await self.ai.analyze_page_value(url, html, title)
        return analysis.should_crawl, analysis
    
    def get_priority_queue(self, urls: List[str]) -> List[str]:
        """
        根据已知信息对URL进行优先级排序
        """
        # 简单的URL优先级规则
        priority_keywords = {
            5: ['login', 'admin', 'signin', '登录', '管理'],
            4: ['upload', 'api', 'register', '注册', '上传'],
            3: ['form', 'submit', 'post', '提交'],
            2: ['list', 'index', 'category', '列表'],
            1: ['detail', 'article', 'about', '详情', '关于'],
        }
        
        def get_url_priority(url: str) -> int:
            url_lower = url.lower()
            for priority, keywords in priority_keywords.items():
                if any(kw in url_lower for kw in keywords):
                    return priority
            return 2  # 默认中等优先级
        
        # 按优先级排序
        sorted_urls = sorted(urls, key=get_url_priority, reverse=True)
        return sorted_urls
    
    def get_stats(self) -> Dict:
        """获取优化统计"""
        return self.ai.get_stats()


# 使用示例
async def demo_smart_crawler():
    """演示智能爬虫"""
    api_key = "your-api-key"
    optimizer = SmartCrawlerOptimizer(api_key)
    
    # 模拟爬取
    test_pages = [
        ("http://example.com/login", "<form><input name='username'><input type='password'></form>", "登录"),
        ("http://example.com/article/123", "<div>文章内容...</div>", "文章详情"),
        ("http://example.com/article/124", "<div>文章内容...</div>", "文章详情"),
        ("http://example.com/admin", "<h1>管理后台</h1>", "管理后台"),
    ]
    
    for url, html, title in test_pages:
        should_crawl, analysis = await optimizer.should_crawl_page(url, html, title)
        print(f"\nURL: {url}")
        print(f"应该爬取: {should_crawl}")
        if analysis:
            print(f"价值分数: {analysis.value_score}")
            print(f"页面类型: {analysis.page_type}")
            print(f"优先级: {analysis.priority}")
            if analysis.is_duplicate:
                print(f"重复原因: {analysis.duplicate_reason}")
    
    print("\n统计信息:")
    print(optimizer.get_stats())


if __name__ == "__main__":
    asyncio.run(demo_smart_crawler())
