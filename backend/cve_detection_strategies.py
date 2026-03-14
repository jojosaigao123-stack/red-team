"""
CVE检测策略模式
使用策略模式重构CVE检测逻辑，提高代码可读性和可维护性
"""

import re
from abc import ABC, abstractmethod
from typing import Dict, Optional
from urllib.parse import urlparse


class CVEDetectionStrategy(ABC):
    """CVE检测策略基类"""
    
    @abstractmethod
    def detect(self, url: str, headers: Dict, html: str, tech_stack: Dict = None) -> tuple[bool, str]:
        """
        检测CVE漏洞
        
        Args:
            url: 目标URL
            headers: 响应头
            html: HTML内容
            tech_stack: 技术栈信息
            
        Returns:
            (是否检测到, 检测方式说明)
        """
        pass


class PatternStrategy(CVEDetectionStrategy):
    """基于Pattern的检测策略"""
    
    def __init__(self, pattern: str):
        self.pattern = pattern
    
    def detect(self, url: str, headers: Dict, html: str, tech_stack: Dict = None) -> tuple[bool, str]:
        """
        基于Pattern检测（只检查响应头和URL路径，不检查HTML内容）
        """
        h = {k.lower(): v for k, v in headers.items()}
        
        # ✅ 检查响应头（真实的应用特征）
        headers_str = str(headers).lower()
        if re.search(self.pattern, headers_str, re.I):
            return True, '响应头特征'
        
        # ✅ 检查URL路径（不包括查询参数）
        url_path = urlparse(url).path.lower()
        if re.search(self.pattern, url_path, re.I):
            return True, 'URL路径特征'
        
        # ❌ 不检查HTML内容（避免博客文章内容导致误报）
        return False, ''


class VersionStrategy(CVEDetectionStrategy):
    """基于版本号的检测策略"""
    
    def __init__(self, tech_name: str, version_lt: str, requires: list = None):
        self.tech_name = tech_name
        self.version_lt = version_lt
        self.requires = requires or []
    
    def detect(self, url: str, headers: Dict, html: str, tech_stack: Dict = None) -> tuple[bool, str]:
        """
        基于版本号检测（带智能条件判断）
        """
        h = {k.lower(): v for k, v in headers.items()}
        
        # 检查是否需要特定条件
        if self.requires and tech_stack:
            detected_features = tech_stack.get('features', set())
            all_conditions_met = all(
                feature in detected_features for feature in self.requires
            )
            if not all_conditions_met:
                return False, ''
        
        # 检测 Server 头
        server = h.get('server', '').lower()
        if self.tech_name.lower() in server:
            version_match = re.search(
                rf'{re.escape(self.tech_name)}/(\d+\.\d+(?:\.\d+)?)',
                server,
                re.I
            )
            if version_match:
                current_version = version_match.group(1)
                if self._compare_versions(current_version, self.version_lt) < 0:
                    return True, f'版本 {current_version} < {self.version_lt}'
        
        # 检测 X-Powered-By 头
        powered_by = h.get('x-powered-by', '').lower()
        if self.tech_name.lower() in powered_by:
            version_match = re.search(
                rf'{re.escape(self.tech_name)}/(\d+\.\d+(?:\.\d+)?)',
                powered_by,
                re.I
            )
            if version_match:
                current_version = version_match.group(1)
                if self._compare_versions(current_version, self.version_lt) < 0:
                    return True, f'版本 {current_version} < {self.version_lt}'
        
        return False, ''
    
    def _compare_versions(self, v1: str, v2: str) -> int:
        """比较版本号"""
        try:
            parts1 = [int(x) for x in v1.split('.')]
            parts2 = [int(x) for x in v2.split('.')]
            
            max_len = max(len(parts1), len(parts2))
            parts1.extend([0] * (max_len - len(parts1)))
            parts2.extend([0] * (max_len - len(parts2)))
            
            for p1, p2 in zip(parts1, parts2):
                if p1 < p2:
                    return -1
                elif p1 > p2:
                    return 1
            return 0
        except:
            return 0


class CookieStrategy(CVEDetectionStrategy):
    """基于Cookie的检测策略"""
    
    def __init__(self, cookie_name: str):
        self.cookie_name = cookie_name
    
    def detect(self, url: str, headers: Dict, html: str, tech_stack: Dict = None) -> tuple[bool, str]:
        """
        基于Cookie检测
        """
        h = {k.lower(): v for k, v in headers.items()}
        cookies = h.get('set-cookie', '').lower()
        
        if self.cookie_name.lower() in cookies:
            return True, f'Cookie: {self.cookie_name}'
        
        return False, ''


class HeaderStrategy(CVEDetectionStrategy):
    """基于特定响应头的检测策略"""
    
    def __init__(self, header_name: str, pattern: str = None):
        self.header_name = header_name
        self.pattern = pattern
    
    def detect(self, url: str, headers: Dict, html: str, tech_stack: Dict = None) -> tuple[bool, str]:
        """
        基于特定响应头检测
        """
        h = {k.lower(): v for k, v in headers.items()}
        header_value = h.get(self.header_name.lower(), '')
        
        if not header_value:
            return False, ''
        
        if self.pattern:
            if re.search(self.pattern, header_value, re.I):
                return True, f'{self.header_name}响应头'
        else:
            return True, f'{self.header_name}响应头'
        
        return False, ''


class CVEDetector:
    """CVE检测器 - 使用策略模式"""
    
    def __init__(self, cve_entry: Dict):
        self.cve_entry = cve_entry
        self.strategy = self._create_strategy()
    
    def _create_strategy(self) -> Optional[CVEDetectionStrategy]:
        """根据CVE条目创建检测策略"""
        
        # 1. Pattern策略
        if 'pattern' in self.cve_entry:
            return PatternStrategy(self.cve_entry['pattern'])
        
        # 2. Version策略
        if 'version_lt' in self.cve_entry:
            tech_name = self.cve_entry.get('tech_name', '')
            version_lt = self.cve_entry['version_lt']
            requires = self.cve_entry.get('requires', [])
            return VersionStrategy(tech_name, version_lt, requires)
        
        # 3. Cookie策略
        if 'cookie' in self.cve_entry:
            return CookieStrategy(self.cve_entry['cookie'])
        
        # 4. Header策略
        if 'header' in self.cve_entry:
            header_name = self.cve_entry['header']
            pattern = self.cve_entry.get('pattern')
            return HeaderStrategy(header_name, pattern)
        
        return None
    
    def detect(self, url: str, headers: Dict, html: str, tech_stack: Dict = None) -> tuple[bool, str]:
        """
        执行检测
        
        Returns:
            (是否检测到, 检测方式说明)
        """
        if not self.strategy:
            return False, ''
        
        return self.strategy.detect(url, headers, html, tech_stack)


# 工厂函数
def create_cve_detector(cve_entry: Dict, tech_name: str = '') -> CVEDetector:
    """
    创建CVE检测器
    
    Args:
        cve_entry: CVE条目
        tech_name: 技术名称（用于版本检测）
        
    Returns:
        CVEDetector实例
    """
    # 为版本检测添加tech_name
    if 'version_lt' in cve_entry and tech_name:
        cve_entry = {**cve_entry, 'tech_name': tech_name}
    
    return CVEDetector(cve_entry)


# 示例用法
if __name__ == '__main__':
    # 测试Pattern策略
    print("测试Pattern策略:")
    pattern_entry = {
        'pattern': r'struts|\.action|\.do',
        'cve': 'CVE-2023-50164',
        'severity': 'critical',
        'desc': 'Struts2 文件上传 RCE'
    }
    
    detector = create_cve_detector(pattern_entry)
    
    # 测试1: 响应头包含struts
    headers1 = {'Server': 'Apache-Coyote/1.1', 'X-Powered-By': 'Struts'}
    detected, method = detector.detect('http://example.com', headers1, '', None)
    print(f"  测试1 (响应头包含struts): {detected}, 方法: {method}")
    
    # 测试2: URL路径包含.action
    headers2 = {'Server': 'nginx'}
    detected, method = detector.detect('http://example.com/login.action', headers2, '', None)
    print(f"  测试2 (URL包含.action): {detected}, 方法: {method}")
    
    # 测试3: 只有HTML内容包含struts（应该不检测）
    headers3 = {'Server': 'nginx'}
    html3 = '<html><body>这是一篇关于Struts2的文章</body></html>'
    detected, method = detector.detect('http://example.com/article', headers3, html3, None)
    print(f"  测试3 (只有HTML包含struts): {detected}, 方法: {method}")
    
    # 测试Version策略
    print("\n测试Version策略:")
    version_entry = {
        'version_lt': '8.3.0',
        'cve': 'CVE-2024-2756',
        'severity': 'high',
        'desc': 'PHP Cookie绕过'
    }
    
    detector = create_cve_detector(version_entry, 'PHP')
    
    # 测试4: PHP 7.4.0 < 8.3.0
    headers4 = {'X-Powered-By': 'PHP/7.4.0'}
    detected, method = detector.detect('http://example.com', headers4, '', None)
    print(f"  测试4 (PHP 7.4.0): {detected}, 方法: {method}")
    
    # 测试5: PHP 8.3.0 >= 8.3.0
    headers5 = {'X-Powered-By': 'PHP/8.3.0'}
    detected, method = detector.detect('http://example.com', headers5, '', None)
    print(f"  测试5 (PHP 8.3.0): {detected}, 方法: {method}")
    
    # 测试Cookie策略
    print("\n测试Cookie策略:")
    cookie_entry = {
        'cookie': 'rememberMe',
        'cve': 'CVE-2016-4437',
        'severity': 'critical',
        'desc': 'Shiro 反序列化 RCE'
    }
    
    detector = create_cve_detector(cookie_entry)
    
    # 测试6: Cookie包含rememberMe
    headers6 = {'Set-Cookie': 'rememberMe=deleteMe; Path=/; Max-Age=0'}
    detected, method = detector.detect('http://example.com', headers6, '', None)
    print(f"  测试6 (Cookie包含rememberMe): {detected}, 方法: {method}")
    
    print("\n✅ 策略模式测试完成！")
