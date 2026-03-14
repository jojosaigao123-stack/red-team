"""
简单的扫描测试脚本
测试不同的目标网站
"""

import asyncio
import sys
from scanner import VulnerabilityScanner
from database import get_setting

async def test_scan(target_url: str, use_vision: bool = False):
    """测试扫描功能"""
    print(f"\n{'='*60}")
    print(f"测试目标: {target_url}")
    print(f"视觉模式: {use_vision}")
    print(f"{'='*60}\n")
    
    # 获取 API Key
    api_key = await get_setting('qwen_api_key')
    if not api_key:
        print("错误: 未配置 API Key")
        return
    
    # 创建扫描器
    config = {
        'maxDepth': 2,
        'maxPages': 10,
        'maxActionsPerPage': 3,
        'useVision': use_vision,
        'enableXSS': True,
        'enableSQLi': True,
        'enableCSRF': True,
        'enableSSRF': True,
        'enableCVE': True,
        'enableHeaders': True,
        'enableSensitive': True,
        'enablePathTraversal': True,
    }
    
    scanner = VulnerabilityScanner(
        target=target_url,
        api_key=api_key,
        config=config
    )
    
    pages_count = 0
    vulns_count = 0
    
    try:
        async for event in scanner.scan():
            if event.type == "log":
                level = event.data.get('level', 'info')
                message = event.data.get('message', '')
                prefix = {
                    'info': '[INFO]',
                    'success': '[✓]',
                    'warning': '[!]',
                    'error': '[✗]'
                }.get(level, '[INFO]')
                print(f"{prefix} {message}")
            
            elif event.type == "progress":
                pages_count = event.data.get('pages_crawled', 0)
                vulns_count = event.data.get('vulns_found', 0)
                phase = event.data.get('phase', 'unknown')
                print(f"[进度] 阶段: {phase}, 页面: {pages_count}, 漏洞: {vulns_count}")
            
            elif event.type == "page_crawled":
                url = event.data.get('url', '')
                links = event.data.get('links_count', 0)
                forms = event.data.get('forms_count', 0)
                print(f"[页面] {url} - 链接: {links}, 表单: {forms}")
            
            elif event.type == "vulnerability_found":
                vuln_type = event.data.get('type', '')
                severity = event.data.get('severity', '')
                location = event.data.get('location', '')
                desc = event.data.get('description', '')
                print(f"[漏洞] [{severity.upper()}] {vuln_type} - {location}")
                print(f"       {desc}")
            
            elif event.type == "tech_detected":
                tech = event.data.get('tech', {})
                if tech.get('server'):
                    print(f"[技术栈] 服务器: {tech['server']['name']}")
                if tech.get('language'):
                    print(f"[技术栈] 语言: {tech['language']}")
            
            elif event.type == "complete":
                print(f"\n{'='*60}")
                print(f"扫描完成!")
                print(f"页面数: {event.data.get('pages_scanned', 0)}")
                print(f"漏洞数: {event.data.get('total_vulnerabilities', 0)}")
                print(f"耗时: {event.data.get('duration', 0) / 1000:.2f} 秒")
                by_severity = event.data.get('by_severity', {})
                print(f"严重程度分布: Critical={by_severity.get('critical', 0)}, "
                      f"High={by_severity.get('high', 0)}, "
                      f"Medium={by_severity.get('medium', 0)}, "
                      f"Low={by_severity.get('low', 0)}")
                print(f"{'='*60}\n")
            
            elif event.type == "error":
                error = event.data.get('error', '')
                print(f"[✗] 错误: {error}")
    
    except KeyboardInterrupt:
        print("\n[!] 用户中断扫描")
        scanner.stop()
    except Exception as e:
        print(f"[✗] 扫描异常: {e}")
        import traceback
        traceback.print_exc()


async def main():
    """主函数"""
    # 测试多个目标
    test_targets = [
        # 推荐的测试目标（反爬虫较弱）
        ("http://testphp.vulnweb.com/", False),  # 专门的漏洞测试网站
        ("http://www.baidu.com", False),  # 百度（测试基本功能）
        
        # 如果上面的都成功，可以尝试原目标
        # ("https://www.stiei.edu.cn/", False),
    ]
    
    if len(sys.argv) > 1:
        # 命令行指定目标
        target = sys.argv[1]
        use_vision = len(sys.argv) > 2 and sys.argv[2].lower() == 'true'
        await test_scan(target, use_vision)
    else:
        # 测试所有目标
        for target, use_vision in test_targets:
            await test_scan(target, use_vision)
            print("\n" + "="*60 + "\n")


if __name__ == '__main__':
    asyncio.run(main())
