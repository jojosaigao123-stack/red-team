# -*- coding: utf-8 -*-
"""
测试智能爬虫 LLM 模式
使用数据库中的API key
"""

import asyncio
import sqlite3
from smart_crawler import SmartCrawlerOptimizer


def get_api_key_from_db():
    """从数据库获取API key"""
    try:
        conn = sqlite3.connect('scanner.db')
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key='qwen_api_key'")
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return result[0]
        else:
            return None
    except Exception as e:
        print(f"❌ 读取数据库失败: {e}")
        return None


async def test_llm_mode():
    """测试LLM智能模式"""
    print("=" * 60)
    print("测试: LLM智能模式")
    print("=" * 60)
    
    # 从数据库获取API key
    api_key = get_api_key_from_db()
    
    if not api_key:
        print("\n❌ 未找到API key")
        return
    
    print(f"\n✅ 找到API key: {api_key[:20]}...")
    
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
        <head><title>用户登录</title></head>
        <body>
            <h1>用户登录</h1>
            <form action="/login" method="post">
                <label>用户名:</label>
                <input type="text" name="username" placeholder="请输入用户名">
                <label>密码:</label>
                <input type="password" name="password" placeholder="请输入密码">
                <button type="submit">登录</button>
                <a href="/register">还没有账号？立即注册</a>
            </form>
        </body>
        </html>
        """, "用户登录"),
        
        ("http://example.com/dashboard", """
        <html>
        <head><title>控制面板</title></head>
        <body>
            <h1>欢迎来到控制面板</h1>
            <div class="stats">
                <div class="stat-card">
                    <h3>用户总数</h3>
                    <p>1,234</p>
                </div>
                <div class="stat-card">
                    <h3>订单总数</h3>
                    <p>5,678</p>
                </div>
            </div>
            <div class="actions">
                <form action="/settings" method="post">
                    <h2>网站设置</h2>
                    <input type="text" name="site_name" placeholder="网站名称">
                    <input type="text" name="site_url" placeholder="网站URL">
                    <button>保存设置</button>
                </form>
            </div>
        </body>
        </html>
        """, "控制面板"),
        
        ("http://example.com/article/123", """
        <html>
        <head><title>文章详情</title></head>
        <body>
            <article>
                <h1>这是一篇文章标题</h1>
                <div class="meta">
                    <span>作者: 张三</span>
                    <span>发布时间: 2026-01-19</span>
                </div>
                <div class="content">
                    <p>这是文章的内容...</p>
                    <p>更多内容...</p>
                </div>
                <div class="comments">
                    <h3>评论</h3>
                    <div class="comment">评论1</div>
                    <div class="comment">评论2</div>
                </div>
            </article>
        </body>
        </html>
        """, "文章详情"),
        
        ("http://example.com/upload", """
        <html>
        <head><title>文件上传</title></head>
        <body>
            <h1>上传文件</h1>
            <form action="/upload" method="post" enctype="multipart/form-data">
                <label>选择文件:</label>
                <input type="file" name="file" accept="image/*,application/pdf">
                <label>文件描述:</label>
                <textarea name="description" placeholder="请输入文件描述"></textarea>
                <button type="submit">上传</button>
            </form>
        </body>
        </html>
        """, "文件上传"),
        
        ("http://example.com/about", """
        <html>
        <head><title>关于我们</title></head>
        <body>
            <h1>关于我们</h1>
            <p>我们是一家专业的公司...</p>
            <p>联系方式: contact@example.com</p>
        </body>
        </html>
        """, "关于我们"),
    ]
    
    print("\n开始AI分析页面...\n")
    
    for url, html, title in test_pages:
        print(f"{'=' * 60}")
        print(f"分析: {url}")
        print(f"标题: {title}")
        print(f"{'=' * 60}")
        
        try:
            should_crawl, analysis = await optimizer.should_crawl_page(url, html, title)
            
            status = "✅ 爬取" if should_crawl else "⏭️ 跳过"
            print(f"\n{status}")
            print(f"  页面类型: {analysis.page_type}")
            print(f"  价值分数: {analysis.value_score:.2f}")
            print(f"  优先级: {analysis.priority}")
            
            if analysis.features:
                print(f"\n  页面特征:")
                print(f"    - 表单数量: {analysis.features.get('form_count', 0)}")
                print(f"    - 输入框数量: {analysis.features.get('input_count', 0)}")
                print(f"    - 链接数量: {analysis.features.get('link_count', 0)}")
                print(f"    - 有登录: {analysis.features.get('has_login', False)}")
                print(f"    - 有注册: {analysis.features.get('has_register', False)}")
                print(f"    - 有上传: {analysis.features.get('has_upload', False)}")
            
            if analysis.is_duplicate:
                print(f"\n  ⚠️  重复原因: {analysis.duplicate_reason}")
            
            print()
            
        except Exception as e:
            print(f"\n❌ 分析失败: {e}\n")
    
    # 输出统计
    stats = optimizer.get_stats()
    print("\n" + "=" * 60)
    print("📊 统计信息")
    print("=" * 60)
    print(f"总分析: {stats['total_analyzed']} 个页面")
    print(f"发现重复: {stats['duplicates_found']} 个")
    print(f"跳过低价值: {stats['low_value_skipped']} 个")
    print(f"爬取高价值: {stats['high_value_crawled']} 个")
    print(f"效率: {stats['efficiency']:.1%}")
    print()


async def test_comparison():
    """对比纯规则模式和LLM模式"""
    print("\n" + "=" * 60)
    print("对比测试: 纯规则 vs LLM")
    print("=" * 60)
    
    api_key = get_api_key_from_db()
    if not api_key:
        print("\n❌ 未找到API key")
        return
    
    # 测试页面
    test_url = "http://example.com/admin/settings"
    test_html = """
    <html>
    <head><title>管理员设置</title></head>
    <body>
        <h1>管理员设置面板</h1>
        <div class="admin-panel">
            <form action="/admin/update" method="post">
                <h2>系统配置</h2>
                <input type="text" name="config_key">
                <input type="text" name="config_value">
                <button>更新配置</button>
            </form>
            <form action="/admin/users" method="post">
                <h2>用户管理</h2>
                <input type="text" name="user_id">
                <button>查询用户</button>
            </form>
        </div>
    </body>
    </html>
    """
    test_title = "管理员设置"
    
    print(f"\n测试页面: {test_url}")
    print(f"标题: {test_title}\n")
    
    # 测试1: 纯规则模式
    print("【纯规则模式】")
    optimizer_rule = SmartCrawlerOptimizer(
        api_key="",
        config={'use_ai_evaluation': False}
    )
    should_crawl_rule, analysis_rule = await optimizer_rule.should_crawl_page(
        test_url, test_html, test_title
    )
    print(f"  结果: {'✅ 爬取' if should_crawl_rule else '⏭️ 跳过'}")
    print(f"  页面类型: {analysis_rule.page_type}")
    print(f"  价值分数: {analysis_rule.value_score:.2f}")
    print(f"  优先级: {analysis_rule.priority}")
    
    # 测试2: LLM模式
    print("\n【LLM智能模式】")
    optimizer_llm = SmartCrawlerOptimizer(
        api_key=api_key,
        config={
            'use_ai_evaluation': True,
            'llm_model': 'qwen-plus',
        }
    )
    
    try:
        should_crawl_llm, analysis_llm = await optimizer_llm.should_crawl_page(
            test_url, test_html, test_title
        )
        print(f"  结果: {'✅ 爬取' if should_crawl_llm else '⏭️ 跳过'}")
        print(f"  页面类型: {analysis_llm.page_type}")
        print(f"  价值分数: {analysis_llm.value_score:.2f}")
        print(f"  优先级: {analysis_llm.priority}")
    except Exception as e:
        print(f"  ❌ LLM分析失败: {e}")
    
    print()


async def main():
    """运行所有测试"""
    print("\n" + "🤖" * 30)
    print("智能爬虫 LLM 模式测试")
    print("🤖" * 30 + "\n")
    
    # 测试1: LLM模式完整测试
    await test_llm_mode()
    
    # 测试2: 对比测试
    await test_comparison()
    
    print("=" * 60)
    print("✅ 所有测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
