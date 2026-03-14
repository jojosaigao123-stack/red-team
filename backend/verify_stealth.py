"""
快速验证 Stealth 安装和功能
"""

import sys

print("="*60)
print("验证 Playwright Stealth 安装")
print("="*60)

# 1. 检查 playwright-stealth 是否已安装
print("\n[1/3] 检查 playwright-stealth 包...")
try:
    from playwright_stealth.stealth import Stealth
    print("✓ playwright-stealth 已安装")
    STEALTH_AVAILABLE = True
except ImportError as e:
    print(f"✗ playwright-stealth 未安装: {e}")
    print("  请运行: pip install playwright-stealth")
    STEALTH_AVAILABLE = False

# 2. 检查 Playwright 是否已安装
print("\n[2/3] 检查 Playwright...")
try:
    from playwright.async_api import async_playwright
    print("✓ Playwright 已安装")
    PLAYWRIGHT_AVAILABLE = True
except ImportError as e:
    print(f"✗ Playwright 未安装: {e}")
    print("  请运行: pip install playwright && playwright install chromium")
    PLAYWRIGHT_AVAILABLE = False

# 3. 检查 scanner.py 中的 Stealth 集成
print("\n[3/3] 检查 scanner.py 中的 Stealth 集成...")
try:
    with open('scanner.py', 'r', encoding='utf-8') as f:
        content = f.read()
        
    checks = [
        ('from playwright_stealth.stealth import Stealth', 'Stealth 导入'),
        ('STEALTH_AVAILABLE = True', 'Stealth 可用标志'),
        ('stealth = Stealth()', 'Stealth 实例化'),
        ('stealth.apply_stealth(self.page)', 'Stealth 应用'),
        ('[Stealth] Playwright Stealth 已启用', 'Stealth 日志'),
    ]
    
    all_ok = True
    for check_str, desc in checks:
        if check_str in content:
            print(f"  ✓ {desc}")
        else:
            print(f"  ✗ {desc} - 未找到")
            all_ok = False
    
    if all_ok:
        print("✓ scanner.py 中的 Stealth 集成正确")
    else:
        print("✗ scanner.py 中的 Stealth 集成不完整")
        
except Exception as e:
    print(f"✗ 读取 scanner.py 失败: {e}")

# 总结
print("\n" + "="*60)
print("验证结果:")
print("="*60)

if STEALTH_AVAILABLE and PLAYWRIGHT_AVAILABLE:
    print("✓ 所有依赖已安装，Stealth 功能可用")
    print("\n下一步:")
    print("1. 刷新浏览器: http://localhost:8000")
    print("2. 输入测试目标: http://testphp.vulnweb.com/")
    print("3. 不勾选视觉模式")
    print("4. 点击开始扫描")
    print("5. 观察日志中是否出现 '[Stealth] Playwright Stealth 已启用'")
    sys.exit(0)
else:
    print("✗ 缺少依赖，请先安装:")
    if not STEALTH_AVAILABLE:
        print("  pip install playwright-stealth")
    if not PLAYWRIGHT_AVAILABLE:
        print("  pip install playwright && playwright install chromium")
    sys.exit(1)
