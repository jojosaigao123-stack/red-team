"""
安装 Playwright Stealth 插件
"""

import subprocess
import sys

def install_stealth():
    """安装 playwright-stealth"""
    print("正在安装 playwright-stealth...")
    
    try:
        # 安装 playwright-stealth
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright-stealth"])
        print("✓ playwright-stealth 安装成功!")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 安装失败: {e}")
        return False

if __name__ == '__main__':
    success = install_stealth()
    
    if success:
        print("\n" + "="*60)
        print("安装完成！现在可以使用增强的反反爬虫功能了。")
        print("="*60)
        print("\n新增功能:")
        print("1. ✓ Playwright Stealth 插件 - 自动隐藏浏览器自动化特征")
        print("2. ✓ 人类行为模拟 - 随机鼠标移动、滚动、延迟")
        print("3. ✓ 更强的 webdriver 隐藏 - 覆盖更多浏览器特征")
        print("4. ✓ 真实浏览器指纹 - 模拟真实的 Chrome 浏览器")
        print("\n重启后端服务以应用更改:")
        print("  Ctrl+C 停止当前服务")
        print("  python main.py 重新启动")
        print("="*60)
    else:
        print("\n安装失败，请手动安装:")
        print("  pip install playwright-stealth")
