"""
扫描器改进模块 - 基于51cg1.com红队测试反馈

改进内容:
1. 智能重定向检测 - 识别301重定向到首页的情况
2. 静态博客专用检测模式 - 针对Typecho/WordPress等CMS
3. 安全响应头质量检测 - 不仅检测存在，还检测配置质量
4. CMS指纹识别增强 - 支持版本检测和CVE匹配
"""

import re
import aiohttp
from typing import Dict, List, Set, Optional, Tuple
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass


@dataclass
class RedirectAnalysis:
    """重定向分析结果"""
    is_redirect: bool
    status_code: int
    location: str
    is_homepage_redirect: bool  # 是否重定向到首页（文件不存在的标志）
    is_valid_resource: bool  # 是否是真实存在的资源


@dataclass
class SecurityHeaderQuality:
    """安全响应头质量评估"""
    header_name: str
    exists: bool
    value: str
    quality: str  # GOOD, WEAK, MISSING
    issues: List[str]
    recommendations: List[str]


@dataclass
class CMSFingerprint:
    """CMS指纹识别结果"""
    name: str
    version: Optional[str]
    confidence: float  # 0.0-1.0
    indicators: List[str]  # 识别依据
    known_cves: List[str]  # 已知CVE列表
    admin_paths: List[str]  # 可能的后台路径
    sensitive_files: List[str]  # 敏感文件路径


class RedirectDetector:
    """智能重定向检测器"""
    
    # 首页路径模式
    HOMEPAGE_PATTERNS = [
        '/',
        '/index.html',
        '/index.php',
        '/index.htm',
        '/home',
        '/main',
        '/default.html',
        '/default.php',
    ]
    
    @classmethod
    async def analyze_redirect(cls, url: str, response: aiohttp.ClientResponse, 
                               html: str = "") -> RedirectAnalysis:
        """
        分析重定向是否表示资源不存在
        
        Args:
            url: 请求的URL
            response: HTTP响应对象
            html: 响应HTML内容
        
        Returns:
            RedirectAnalysis对象
        """
        status_code = response.status
        is_redirect = status_code in [301, 302, 303, 307, 308]
        
        if not is_redirect:
            return RedirectAnalysis(
                is_redirect=False,
                status_code=status_code,
                location="",
                is_homepage_redirect=False,
                is_valid_resource=status_code == 200
            )
        
        # 获取重定向目标
        location = response.headers.get('Location', '')
        
        # 判断是否重定向到首页
        is_homepage_redirect = cls._is_homepage_redirect(location, url)
        
        # 如果重定向到首页，说明资源不存在
        is_valid_resource = not is_homepage_redirect
        
        return RedirectAnalysis(
            is_redirect=True,
            status_code=status_code,
            location=location,
            is_homepage_redirect=is_homepage_redirect,
            is_valid_resource=is_valid_resource
        )
    
    @classmethod
    def _is_homepage_redirect(cls, location: str, original_url: str) -> bool:
        """判断是否重定向到首页"""
        if not location:
            return False
        
        # 解析URL
        parsed_original = urlparse(original_url)
        parsed_location = urlparse(location)
        
        # 相对路径转绝对路径
        if not parsed_location.scheme:
            location = urljoin(original_url, location)
            parsed_location = urlparse(location)
        
        # 检查是否重定向到首页路径
        location_path = parsed_location.path.lower()
        
        for homepage_pattern in cls.HOMEPAGE_PATTERNS:
            if location_path == homepage_pattern or location_path == homepage_pattern + '/':
                return True
        
        # 检查是否重定向到根域名
        if parsed_location.netloc == parsed_original.netloc and location_path in ['/', '']:
            return True
        
        return False


class SecurityHeaderAnalyzer:
    """安全响应头质量分析器"""
    
    @classmethod
    def analyze_csp(cls, csp_value: str) -> SecurityHeaderQuality:
        """分析Content-Security-Policy质量"""
        issues = []
        recommendations = []
        
        if not csp_value:
            return SecurityHeaderQuality(
                header_name='Content-Security-Policy',
                exists=False,
                value='',
                quality='MISSING',
                issues=['缺少CSP响应头'],
                recommendations=["添加CSP: default-src 'self'"]
            )
        
        csp_lower = csp_value.lower()
        
        # 检查常见问题
        if 'unsafe-inline' in csp_lower:
            issues.append("允许内联脚本 (unsafe-inline)")
            recommendations.append("移除 unsafe-inline，使用 nonce 或 hash")
        
        if 'unsafe-eval' in csp_lower:
            issues.append("允许 eval() (unsafe-eval)")
            recommendations.append("移除 unsafe-eval")
        
        if "default-src *" in csp_lower or "script-src *" in csp_lower:
            issues.append("允许所有来源 (*)")
            recommendations.append("限制为特定域名或 'self'")
        
        if 'http:' in csp_lower and 'https:' in csp_lower:
            issues.append("同时允许HTTP和HTTPS")
            recommendations.append("仅允许HTTPS")
        
        # 判断质量
        if len(issues) >= 3:
            quality = 'WEAK'
        elif len(issues) >= 1:
            quality = 'MEDIUM'
        else:
            quality = 'GOOD'
        
        return SecurityHeaderQuality(
            header_name='Content-Security-Policy',
            exists=True,
            value=csp_value,
            quality=quality,
            issues=issues,
            recommendations=recommendations
        )
    
    @classmethod
    def analyze_x_frame_options(cls, value: str) -> SecurityHeaderQuality:
        """分析X-Frame-Options质量"""
        issues = []
        recommendations = []
        
        if not value:
            return SecurityHeaderQuality(
                header_name='X-Frame-Options',
                exists=False,
                value='',
                quality='MISSING',
                issues=['缺少X-Frame-Options响应头'],
                recommendations=["添加: X-Frame-Options: DENY 或 SAMEORIGIN"]
            )
        
        value_upper = value.upper()
        
        if value_upper not in ['DENY', 'SAMEORIGIN']:
            issues.append(f"配置值不标准: {value}")
            recommendations.append("使用 DENY 或 SAMEORIGIN")
            quality = 'WEAK'
        else:
            quality = 'GOOD'
        
        return SecurityHeaderQuality(
            header_name='X-Frame-Options',
            exists=True,
            value=value,
            quality=quality,
            issues=issues,
            recommendations=recommendations
        )
    
    @classmethod
    def analyze_hsts(cls, value: str, is_https: bool) -> SecurityHeaderQuality:
        """分析Strict-Transport-Security质量"""
        issues = []
        recommendations = []
        
        if not is_https:
            return SecurityHeaderQuality(
                header_name='Strict-Transport-Security',
                exists=False,
                value='',
                quality='N/A',
                issues=['网站未使用HTTPS'],
                recommendations=['先启用HTTPS']
            )
        
        if not value:
            return SecurityHeaderQuality(
                header_name='Strict-Transport-Security',
                exists=False,
                value='',
                quality='MISSING',
                issues=['HTTPS网站缺少HSTS'],
                recommendations=["添加: Strict-Transport-Security: max-age=31536000; includeSubDomains"]
            )
        
        # 检查max-age
        max_age_match = re.search(r'max-age=(\d+)', value, re.I)
        if max_age_match:
            max_age = int(max_age_match.group(1))
            if max_age < 31536000:  # 1年
                issues.append(f"max-age过短: {max_age}秒")
                recommendations.append("建议至少1年: max-age=31536000")
        else:
            issues.append("缺少max-age参数")
            recommendations.append("添加: max-age=31536000")
        
        # 检查includeSubDomains
        if 'includesubdomains' not in value.lower():
            issues.append("未包含子域名")
            recommendations.append("添加: includeSubDomains")
        
        # 判断质量
        if len(issues) >= 2:
            quality = 'WEAK'
        elif len(issues) == 1:
            quality = 'MEDIUM'
        else:
            quality = 'GOOD'
        
        return SecurityHeaderQuality(
            header_name='Strict-Transport-Security',
            exists=True,
            value=value,
            quality=quality,
            issues=issues,
            recommendations=recommendations
        )
    
    @classmethod
    def analyze_all_headers(cls, headers: Dict[str, str], url: str) -> List[SecurityHeaderQuality]:
        """分析所有安全响应头"""
        results = []
        h = {k.lower(): v for k, v in headers.items()}
        is_https = url.startswith('https://')
        
        # CSP
        results.append(cls.analyze_csp(h.get('content-security-policy', '')))
        
        # X-Frame-Options
        results.append(cls.analyze_x_frame_options(h.get('x-frame-options', '')))
        
        # HSTS
        results.append(cls.analyze_hsts(h.get('strict-transport-security', ''), is_https))
        
        # X-Content-Type-Options
        xct = h.get('x-content-type-options', '')
        if not xct:
            results.append(SecurityHeaderQuality(
                header_name='X-Content-Type-Options',
                exists=False,
                value='',
                quality='MISSING',
                issues=['缺少X-Content-Type-Options'],
                recommendations=["添加: X-Content-Type-Options: nosniff"]
            ))
        elif xct.lower() != 'nosniff':
            results.append(SecurityHeaderQuality(
                header_name='X-Content-Type-Options',
                exists=True,
                value=xct,
                quality='WEAK',
                issues=[f'配置值不正确: {xct}'],
                recommendations=["应设置为: nosniff"]
            ))
        else:
            results.append(SecurityHeaderQuality(
                header_name='X-Content-Type-Options',
                exists=True,
                value=xct,
                quality='GOOD',
                issues=[],
                recommendations=[]
            ))
        
        return results


class CMSDetector:
    """CMS指纹识别器（增强版）"""
    
    # CMS特征库
    CMS_SIGNATURES = {
        'WordPress': {
            'html_patterns': [
                r'wp-content',
                r'wp-includes',
                r'wordpress',
                r'/wp-json/',
            ],
            'meta_patterns': [
                r'<meta name="generator" content="WordPress ([0-9.]+)"',
            ],
            'paths': [
                '/wp-admin/',
                '/wp-login.php',
                '/wp-json/wp/v2/users',
                '/readme.html',
                '/license.txt',
            ],
            'headers': {},
            'admin_paths': ['/wp-admin/', '/wp-login.php'],
            'sensitive_files': [
                '/wp-config.php',
                '/wp-config.php.bak',
                '/.git/config',
                '/readme.html',
            ],
        },
        'Typecho': {
            'html_patterns': [
                r'/usr/themes/',
                r'/usr/plugins/',
                r'typecho',
                r'Typecho',
            ],
            'meta_patterns': [
                r'<meta name="generator" content="Typecho ([0-9.]+)"',
            ],
            'paths': [
                '/admin/',
                '/admin/login.php',
                '/install.php',
                '/install/',
            ],
            'headers': {},
            'admin_paths': ['/admin/', '/admin/login.php'],
            'sensitive_files': [
                '/config.inc.php',
                '/install.php',
                '/.git/config',
            ],
        },
        'Drupal': {
            'html_patterns': [
                r'drupal',
                r'sites/default',
                r'/core/misc/drupal',
            ],
            'meta_patterns': [
                r'<meta name="Generator" content="Drupal ([0-9.]+)"',
            ],
            'paths': [
                '/user/login',
                '/admin',
                '/CHANGELOG.txt',
            ],
            'headers': {
                'x-drupal-cache': r'.*',
                'x-generator': r'Drupal.*',
            },
            'admin_paths': ['/user/login', '/admin'],
            'sensitive_files': [
                '/sites/default/settings.php',
                '/CHANGELOG.txt',
                '/.git/config',
            ],
        },
        'Joomla': {
            'html_patterns': [
                r'joomla',
                r'/administrator/',
                r'/components/com_',
            ],
            'meta_patterns': [
                r'<meta name="generator" content="Joomla! ([0-9.]+)"',
            ],
            'paths': [
                '/administrator/',
                '/administrator/index.php',
            ],
            'headers': {},
            'admin_paths': ['/administrator/'],
            'sensitive_files': [
                '/configuration.php',
                '/.git/config',
            ],
        },
        'ThinkPHP': {
            'html_patterns': [
                r'thinkphp',
                r'think\\\\',
                r'/public/index.php',
            ],
            'meta_patterns': [],
            'paths': [
                '/index.php/Home',
                '/public/',
            ],
            'headers': {},
            'admin_paths': ['/admin.php', '/index.php/admin'],
            'sensitive_files': [
                '/.env',
                '/config/database.php',
                '/.git/config',
            ],
        },
        'Laravel': {
            'html_patterns': [
                r'laravel',
                r'csrf-token',
            ],
            'meta_patterns': [],
            'paths': [
                '/login',
                '/register',
            ],
            'headers': {},
            'cookies': ['laravel_session', 'XSRF-TOKEN'],
            'admin_paths': ['/admin', '/login'],
            'sensitive_files': [
                '/.env',
                '/storage/logs/laravel.log',
                '/.git/config',
            ],
        },
    }
    
    @classmethod
    async def detect_cms(cls, url: str, html: str, headers: Dict[str, str]) -> Optional[CMSFingerprint]:
        """
        检测CMS类型和版本
        
        Returns:
            CMSFingerprint对象，如果未检测到则返回None
        """
        h = {k.lower(): v for k, v in headers.items()}
        html_lower = html.lower()
        
        for cms_name, signatures in cls.CMS_SIGNATURES.items():
            confidence = 0.0
            indicators = []
            version = None
            
            # 检查HTML特征
            for pattern in signatures.get('html_patterns', []):
                if re.search(pattern, html, re.I):
                    confidence += 0.2
                    indicators.append(f'HTML特征: {pattern}')
            
            # 检查meta标签（可以提取版本）
            for pattern in signatures.get('meta_patterns', []):
                match = re.search(pattern, html, re.I)
                if match:
                    confidence += 0.3
                    version = match.group(1) if match.groups() else None
                    indicators.append(f'Meta标签: generator={cms_name}')
            
            # 检查响应头
            for header_key, header_pattern in signatures.get('headers', {}).items():
                header_value = h.get(header_key, '')
                if header_value and re.search(header_pattern, header_value, re.I):
                    confidence += 0.2
                    indicators.append(f'响应头: {header_key}')
            
            # 检查Cookies
            cookies = h.get('set-cookie', '').lower()
            for cookie_name in signatures.get('cookies', []):
                if cookie_name.lower() in cookies:
                    confidence += 0.15
                    indicators.append(f'Cookie: {cookie_name}')
            
            # 如果置信度足够高，返回结果
            if confidence >= 0.3:  # 至少30%置信度
                return CMSFingerprint(
                    name=cms_name,
                    version=version,
                    confidence=min(confidence, 1.0),
                    indicators=indicators,
                    known_cves=cls._get_known_cves(cms_name, version),
                    admin_paths=signatures.get('admin_paths', []),
                    sensitive_files=signatures.get('sensitive_files', [])
                )
        
        return None
    
    @classmethod
    def _get_known_cves(cls, cms_name: str, version: Optional[str]) -> List[str]:
        """获取已知CVE列表（简化版，实际应查询CVE数据库）"""
        # 这里可以集成CVE数据库查询
        # 暂时返回空列表
        return []


class StaticBlogScanner:
    """静态博客专用扫描器"""
    
    @classmethod
    async def scan_blog_specific_vulns(cls, url: str, cms: Optional[CMSFingerprint], 
                                      session: aiohttp.ClientSession) -> List[Dict]:
        """
        扫描静态博客特有的漏洞
        
        重点:
        1. 后台登录页面
        2. 评论功能XSS
        3. 搜索功能注入
        4. 敏感文件泄露
        """
        vulns = []
        
        if not cms:
            return vulns
        
        # 1. 检测后台登录页面
        for admin_path in cms.admin_paths:
            admin_url = urljoin(url, admin_path)
            try:
                async with session.get(admin_url, timeout=aiohttp.ClientTimeout(total=5), 
                                      allow_redirects=False) as response:
                    if response.status == 200:
                        vulns.append({
                            'type': 'info',
                            'severity': 'medium',
                            'location': admin_url,
                            'description': f'{cms.name} 后台登录页面暴露',
                            'recommendation': '建议限制访问IP或添加额外认证'
                        })
            except:
                pass
        
        # 2. 检测敏感文件
        for sensitive_file in cms.sensitive_files:
            file_url = urljoin(url, sensitive_file)
            try:
                async with session.get(file_url, timeout=aiohttp.ClientTimeout(total=5), 
                                      allow_redirects=False) as response:
                    # 使用重定向检测器
                    redirect_analysis = await RedirectDetector.analyze_redirect(
                        file_url, response, await response.text()
                    )
                    
                    # 只有真实存在的文件才报告
                    if redirect_analysis.is_valid_resource and response.status == 200:
                        vulns.append({
                            'type': 'sensitive_file',
                            'severity': 'high',
                            'location': file_url,
                            'description': f'敏感文件泄露: {sensitive_file}',
                            'recommendation': '删除或限制访问'
                        })
            except:
                pass
        
        return vulns


# 导出
__all__ = [
    'RedirectDetector',
    'RedirectAnalysis',
    'SecurityHeaderAnalyzer',
    'SecurityHeaderQuality',
    'CMSDetector',
    'CMSFingerprint',
    'StaticBlogScanner',
]
