#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的 PHP-FPM 检测测试
"""

def test_fpm(name, headers):
    """测试FPM检测"""
    print(f"\n{'='*50}")
    print(f"测试: {name}")
    
    # 转换为小写字典
    h_lower = {k.lower(): v.lower() for k, v in headers.items()}
    headers_str = str(h_lower)
    
    # 检测FPM特征
    fpm_found = False
    for indicator in ['fpm', 'fastcgi', 'php-fpm']:
        if indicator in headers_str:
            fpm_found = True
            print(f"  检测到FPM特征: {indicator}")
            break
    
    # 提取PHP版本
    powered_by = h_lower.get('x-powered-by', '')
    import re
    version_match = re.search(r'php/(\d+\.\d+(?:\.\d+)?)', powered_by)
    php_version = version_match.group(1) if version_match else None
    
    print(f"  PHP版本: {php_version if php_version else '未检测到'}")
    print(f"  FPM特征: {'检测到' if fpm_found else '未检测到'}")
    
    # 判断是否触发CVE
    if php_version and fpm_found:
        parts = [int(x) for x in php_version.split('.')]
        if parts[0] < 7 or (parts[0] == 7 and parts[1] < 4):
            print(f"  结果: 会触发 CVE-2019-11043")
            return True
    
    print(f"  结果: 不会触发")
    return False

# 测试案例
print("PHP-FPM 检测测试")
print("="*50)

# 1. testphp (不触发)
test_fpm("testphp.vulnweb.com", {
    "Server": "nginx/1.19.0",
    "X-Powered-By": "PHP/5.6.40"
})

# 2. 标准PHP-FPM (触发)
test_fpm("标准 PHP-FPM", {
    "Server": "nginx/1.19.0",
    "X-Powered-By": "PHP/7.3.0-FPM"
})

# 3. 自定义Server头 (触发)
test_fpm("自定义Server + FPM", {
    "Server": "CustomServer/1.0 (PHP-FPM)",
    "X-Powered-By": "PHP/7.3.0"
})

# 4. 非标准格式 (触发)
test_fpm("非标准格式", {
    "Server": "nginx/1.19.0",
    "X-Powered-By": "MyPHP/7.3.0 with FPM"
})

# 5. FastCGI (触发)
test_fpm("FastCGI", {
    "Server": "nginx/1.19.0 (fastcgi)",
    "X-Powered-By": "PHP/7.2.0"
})

# 6. 混淆响应头 (触发)
test_fpm("混淆响应头", {
    "Server": "WebServer/2.0",
    "X-Backend": "php-fpm",
    "X-Powered-By": "PHP/7.3.0"
})

# 7. 只有FPM无版本 (不触发)
test_fpm("只有FPM无版本", {
    "Server": "nginx (fastcgi)",
    "Content-Type": "text/html"
})

print("\n" + "="*50)
print("测试完成")
