#!/usr/bin/env python3
"""
测试 PHP-FPM 检测规则
"""

import sys
import re
from typing import Set, Dict

def detect_php_fpm_features(headers: Dict[str, str], html: str) -> Set[str]:
    """检测 PHP-FPM 特性（优化版：更宽松）"""
    features = set()
    h = {k.lower(): v for k, v in headers.items()}
    html_lower = html.lower()
    
    # PHP-FPM 特征检测（不再要求必须有'php'字样）
    fpm_indicators = [
        'fpm',           # 响应头或HTML中包含fpm
        'fastcgi',       # FastCGI标识
        'php-fpm',       # 明确的PHP-FPM标识
    ]
    
    # 检查所有响应头（转换为字符串）
    headers_str = str(h).lower()
    for indicator in fpm_indicators:
        if indicator in headers_str:
            features.add('php_fpm')
            print(f"✅ [特性检测] 在响应头中检测到 PHP-FPM 特征: {indicator}")
            return features
    
    # 检查HTML
    for indicator in fpm_indicators:
        if indicator in html_lower:
            features.add('php_fpm')
            print(f"✅ [特性检测] 在HTML中检测到 PHP-FPM 特征: {indicator}")
            return features
    
    return features

def extract_php_version(headers: Dict[str, str]) -> str:
    """提取 PHP 版本"""
    h = {k.lower(): v for k, v in headers.items()}
    
    # 从 X-Powered-By 提取
    powered_by = h.get('x-powered-by', '')
    version_match = re.search(r'php/(\d+\.\d+(?:\.\d+)?)', powered_by, re.I)
    if version_match:
        return version_match.group(1)
    
    return None

def compare_versions(v1: str, v2: str) -> int:
    """比较版本号"""
    try:
        parts1 = [int(x) for x in v1.split('.')]
        parts2 = [int(x) for x in v2.split('.')]
        
        # 补齐长度
        max_len = max(len(parts1), len(parts2))
        parts1.extend([0] * (max_len - len(parts1)))
        parts2.extend([0] * (max_len - len(parts2)))
        
        # 逐位比较
        for p1, p2 in zip(parts1, parts2):
            if p1 < p2:
                return -1
            elif p1 > p2:
                return 1
        return 0
    except:
        return 0

def test_php_fpm_detection(test_name: str, headers: Dict[str, str], html: str = ""):
    """测试 PHP-FPM 检测"""
    print(f"\n{'='*60}")
    print(f"测试: {test_name}")
    print(f"{'='*60}")
    
    # 显示响应头
    print("\n📋 响应头:")
    for key, value in headers.items():
        print(f"  {key}: {value}")
    
    # 提取 PHP 版本
    php_version = extract_php_version(headers)
    print(f"\n🔍 PHP 版本: {php_version if php_version else '未检测到'}")
    
    # 检测 PHP-FPM 特性
    features = detect_php_fpm_features(headers, html)
    print(f"\n🎯 检测到的特性: {features if features else '无'}")
    
    # 检查 CVE-2019-11043 条件
    print(f"\n🔐 CVE-2019-11043 检测:")
    
    # 条件1: 版本检测
    version_vulnerable = False
    if php_version:
        compare_result = compare_versions(php_version, "7.4.0")
        version_vulnerable = compare_result < 0
        print(f"  条件1 - 版本检测: {php_version} < 7.4.0 = {version_vulnerable} {'✅' if version_vulnerable else '❌'}")
    else:
        print(f"  条件1 - 版本检测: 未检测到PHP版本 ❌")
    
    # 条件2: PHP-FPM 特性
    fpm_detected = 'php_fpm' in features
    print(f"  条件2 - PHP-FPM特性: {fpm_detected} {'✅' if fpm_detected else '❌'}")
    
    # 最终结果
    vulnerable = version_vulnerable and fpm_detected
    print(f"\n{'🚨' if vulnerable else '✅'} 最终结果: {'会触发 CVE-2019-11043' if vulnerable else '不会触发 CVE-2019-11043'}")
    
    if not vulnerable:
        if not version_vulnerable:
            print(f"  原因: PHP 版本 >= 7.4.0 或未检测到版本")
        elif not fpm_detected:
            print(f"  原因: 未检测到 PHP-FPM 特性")

# ============ 测试案例 ============

print("🧪 PHP-FPM 检测规则测试")
print("=" * 60)

# 测试1: testphp.vulnweb.com (不会触发)
test_php_fpm_detection(
    "testphp.vulnweb.com (传统 PHP)",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/5.6.40",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试2: PHP-FPM 服务器 (会触发)
test_php_fpm_detection(
    "PHP-FPM 服务器 (7.3.0-FPM)",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/7.3.0-FPM",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试3: PHP-FPM 但版本安全 (不会触发)
test_php_fpm_detection(
    "PHP-FPM 服务器 (8.0.0-FPM)",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/8.0.0-FPM",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试4: 旧版本 PHP 但不是 FPM (不会触发)
test_php_fpm_detection(
    "旧版本 PHP (mod_php)",
    {
        "Server": "Apache/2.4.41",
        "X-Powered-By": "PHP/7.2.0",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试5: FastCGI 特征 (会触发)
test_php_fpm_detection(
    "FastCGI 服务器",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/7.3.0",
        "Content-Type": "text/html; charset=UTF-8"
    },
    html="<html><!-- Powered by FastCGI --></html>"
)

# 测试6: 边界版本 7.4.0 (不会触发)
test_php_fpm_detection(
    "PHP-FPM 7.4.0 (边界版本)",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/7.4.0-FPM",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试7: 边界版本 7.3.33 (会触发)
test_php_fpm_detection(
    "PHP-FPM 7.3.33 (最后的7.3版本)",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/7.3.33-FPM",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试8: 自定义Server头但包含fpm (会触发)
test_php_fpm_detection(
    "自定义Server头 + FPM特征",
    {
        "Server": "CustomServer/1.0 (PHP-FPM)",
        "X-Powered-By": "PHP/7.3.0",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试9: X-Powered-By不是标准格式但包含fpm (会触发)
test_php_fpm_detection(
    "非标准X-Powered-By + FPM",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "MyCustomPHP/7.3.0 with FPM support",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试10: 只有fpm特征，没有明确的PHP版本 (会触发特性检测)
test_php_fpm_detection(
    "只有FPM特征，无PHP版本",
    {
        "Server": "nginx/1.19.0 (fastcgi)",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

# 测试11: HTML中包含FPM特征 (会触发)
test_php_fpm_detection(
    "HTML中的FPM特征",
    {
        "Server": "nginx/1.19.0",
        "X-Powered-By": "PHP/7.2.0",
        "Content-Type": "text/html; charset=UTF-8"
    },
    html="<html><meta name='generator' content='PHP-FPM 7.2.0'></html>"
)

# 测试12: 混淆的响应头 (会触发)
test_php_fpm_detection(
    "混淆的响应头",
    {
        "Server": "WebServer/2.0",
        "X-Powered-By": "CustomRuntime/7.3.0",
        "X-Backend": "php-fpm",
        "Content-Type": "text/html; charset=UTF-8"
    }
)

print(f"\n{'='*60}")
print("测试完成！")
print(f"{'='*60}")

print("\n📊 总结:")
print("  ✅ 会触发 CVE-2019-11043 的条件:")
print("     1. PHP 版本 < 7.4.0")
print("     2. 检测到 PHP-FPM 特性 (响应头或HTML包含 'fpm' 或 'fastcgi')")
print("\n  ❌ testphp.vulnweb.com 不会触发:")
print("     原因: 使用传统 PHP，不是 PHP-FPM")
print("\n  🎯 如何找到 PHP-FPM 服务器:")
print("     - Shodan: 'X-Powered-By: PHP FPM'")
print("     - Fofa: 'header=\"PHP\" && header=\"FPM\"'")
print("     - 自己搭建: docker run -d php:7.3-fpm")
