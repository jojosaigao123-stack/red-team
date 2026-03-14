# -*- coding: utf-8 -*-
"""
测试智能爬虫集成
演示纯规则模式和LLM模式的使用
"""

import asyncio
from smart_crawler import SmartCrawlerOptimizer


async def test_rule_based_mode():
    """测试纯规则模式（不需要API key）"""
    print("=" * 60)
    print("测试1: 纯规则模式（不需要API key）")
    print("=" * 60)
    
    # 初始化（纯规则模式）
    optimizer = SmartCrawlerOptimizer(
        api_key="",  # 空的也行
        config={
            'use_ai_evaluation': False,  # 纯规则模式
            'max_list_pages': 5,
            'max_detail_pages': 10,
            'min_value_score': 0.3,
        }
    )
    
    # 测试页面
    test_pages = [
        ("http://example.com/login", "<form><input name='username'><input type='password' name='password'></form>", "用户登录"),
        ("http://example.com/admin", "<h1>管理后台</h1><form><input name='admin_user'></form>", "管理后台"),
        ("http://example.com/article/123", "<div class='article'>文章内容...</div>", "文章详情"),
        ("http://example.com/article/456", "<div class='article'>另一篇文章...</div>", "文章详情"),
        ("http://example.com/article/789", "<div class='article'>又一篇文章...</div>", "文章详情"),
        ("http://example.com/list?page=1", "<ul><li>文章1</li><li>文章2</li></ul>", "文章列表"),
        ("http://example.com/list?page=2", "<ul><li>文章3</li><li>文章4</li></ul>", "文章列表"),
        ("http://example.com/upload", "<form enctype='multipart/form-data'><input type='file' name='file'></form>", "文件上传"),
        ("http://example.com/api/users", '{"users": []}', "用户API"),
        ("http://example.com/about", "<div>关于我们...</div>", "关于页面"),
    ]
    
    print("\n开始分析页面...\n")
    
    for url, html, title in test_pages:
        should_crawl, analysis = await optimizer.should_crawl_page(url, html, title)
        
        status = "✅ 爬取" if should_crawl else "⏭️ 跳过"
        print(f"{status} | {url}")
        print(f"   类型: {analysis.page_type:8s} | 价值: {analysis.value_score:.2f} | 优先级: {analysis.priority}")
        
        if analysis.is_duplicate:
            print(f"   原因: {analysis.duplicate_reason}")
        
        print()
    
    # 输出统计
    stats = optimizer.get_stats()
    print("\n" + "=" * 60)
    print("统计信息:")
    print("=" * 60)
    print(f"总分析: {stats['total_analyzed']} 个页面")
    print(f"发现重复: {stats['duplicates_found']} 个")
    print(f"跳过低价值: {stats['low_value_skipped']} 个")
    print(f"爬取高价值: {stats['high_value_crawled']} 个")
    print(f"效率: {stats['efficiency']:.1%}")
    print()


async def test_ai_mode():
    """测试LLM模式（需要API key）"""
    print("=" * 60)
    print("测试2: LLM智能模式（需要API key）")
    print("=" * 60)
    
    # 从环境变量或配置文件读取API key
    import os
    api_key = os.environ.get('DASHSCOPE_API_KEY', '')
    
    if not api_key:
        print("\n⚠️  未设置 DASHSCOPE_API_KEY 环境变量，跳过LLM模式测试")
        print("   设置方法: export DASHSCOPE_API_KEY='your-api-key'")
        return
    
    # 初始化（LLM模式）
    optimizer = SmartCrawlerOptimizer(
        api_key=api_key,
        config={
            'use_ai_evaluation': True,  # 启用AI评估
            'llm_model': 'qwen-plus',
            'llm_base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
            'max_list_pages': 5,
            'max_detail_pages': 10,
            'min_value_score': 0.3,
        }
    )
    
    # 测试页面（更复杂的场景）
    test_pages = [
        ("http://example.com/login", """
        <html>
        <body>
            <h1>用户登录</h1>
            <form action="/login" method="post">
                <input type="text" name="username" placeholder="用户名">
                <input type="password" name="password" placeholder="密码">
                <button type="submit">登录</button>
            </form>
        </body>
        </html>
        """, "用户登录"),
        
        ("http://example.com/dashboard", """
        <html>
        <body>
            <h1>控制面板</h1>
            <div class="stats">
                <div>用户数: 1000</div>
                <div>订单数: 500</div>
            </div>
            <form action="/settings" method="post">
                <input type="text" name="site_name">
                <button>保存设置</button>
            </form>
        </body>
        </html>
        """, "控制面板"),
    ]
    
    print("\n开始AI分析页面...\n")
    
    for url, html, title in test_pages:
        should_crawl, analysis = await optimizer.should_crawl_page(url, html, title)
        
        status = "✅ 爬取" if should_crawl else "⏭️ 跳过"
        print(f"{status} | {url}")
        print(f"   类型: {analysis.page_type:8s} | 价值: {analysis.value_score:.2f} | 优先级: {analysis.priority}")
        
        if analysis.features:
            print(f"   特征: 表单={analysis.features.get('form_count', 0)}, "
                  f"输入框={analysis.features.get('input_count', 0)}, "
                  f"链接={analysis.features.get('link_count', 0)}")
        
        print()
    
    # 输出统计
    stats = optimizer.get_stats()
    print("\n" + "=" * 60)
    print("统计信息:")
    print("=" * 60)
    print(f"总分析: {stats['total_analyzed']} 个页面")
    print(f"效率: {stats['efficiency']:.1%}")
    print()


async def test_priority_queue():
    """测试优先级队列"""
    print("=" * 60)
    print("测试3: URL优先级排序")
    print("=" * 60)
    
    optimizer = SmartCrawlerOptimizer(
        api_key="",
        config={'use_ai_evaluation': False}
    )
    
    # 测试URL列表
    urls = [
        "http://example.com/article/123",
        "http://example.com/login",
        "http://example.com/about",
        "http://example.com/admin",
        "http://example.com/upload",
        "http://example.com/api/users",
        "http://example.com/list",
        "http://example.com/register",
    ]
    
    print("\n原始URL顺序:")
    for i, url in enumerate(urls, 1):
        print(f"{i}. {url}")
    
    # 排序
    sorted_urls = optimizer.get_priority_queue(urls)
    
    print("\n按优先级排序后:")
    for i, url in enumerate(sorted_urls, 1):
        print(f"{i}. {url}")
    
    print()


async def main():
    """运行所有测试"""
    # 测试1: 纯规则模式
    await test_rule_based_mode()
    
    # 测试2: LLM模式（可选）
    await test_ai_mode()
    
    # 测试3: 优先级队列
    await test_priority_queue()
    
    print("=" * 60)
    print("✅ 所有测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
