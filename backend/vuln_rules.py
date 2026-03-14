"""
漏洞检测规则引擎
基于规则的漏洞检测，不依赖大模型
包含 100+ CVE 漏洞数据库 (2019-2025)
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from urllib.parse import urlparse, parse_qs, urljoin

# 导入 CVE 数据库
from cve_database import CVE_DATABASE


@dataclass
class VulnResult:
    """漏洞检测结果"""
    type: str  # xss, sqli, csrf, ssrf, cve, header, sensitive_data, path_traversal, rce, lfi, xxe
    severity: str  # critical, high, medium, low, info
    location: str  # 漏洞位置
    description: str  # 漏洞描述
    payload: str = ""  # 测试 payload
    test_url: str = ""  # 可点击测试的 URL
    confirmed: bool = False  # 是否已确认
    cve_id: str = ""  # CVE 编号
    remediation: str = ""  # 修复建议


class VulnRuleEngine:
    """漏洞规则检测引擎"""
    
    def __init__(self):
        # 使用外部 CVE 数据库 (100+ 条目)
        self.cve_database = CVE_DATABASE
    
    def analyze(self, url: str, html: str, headers: Dict, forms: List[Dict], 
                inputs: List[Dict], tech_stack: Dict = None) -> List[VulnResult]:
        """分析页面漏洞"""
        vulns = []
        
        # 1. 安全响应头检测
        vulns.extend(self._check_security_headers(url, headers))
        
        # 2. 信息泄露检测
        vulns.extend(self._check_info_disclosure(url, html, headers))
        
        # 3. 注入点检测 (XSS, SQLi, 命令注入等)
        vulns.extend(self._check_injection_points(url, html, forms, inputs))
        
        # 4. CSRF 检测
        vulns.extend(self._check_csrf(url, forms))
        
        # 5. SSRF 检测
        vulns.extend(self._check_ssrf(url, html, forms))
        
        # 6. 路径遍历检测
        vulns.extend(self._check_path_traversal(url))
        
        # 7. 文件上传检测
        vulns.extend(self._check_file_upload(url, forms))
        
        # 8. CVE/已知漏洞检测
        vulns.extend(self._check_cve(url, html, headers, tech_stack))
        
        # 9. 敏感路径检测
        vulns.extend(self._check_sensitive_paths(url, html))
        
        # 10. Cookie 安全检测
        vulns.extend(self._check_cookie_security(url, headers))
        
        return vulns

    def _check_security_headers(self, url: str, headers: Dict) -> List[VulnResult]:
        """检测安全响应头"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        
        # 必须的安全头
        required_headers = [
            ('x-frame-options', 'medium', '点击劫持防护', 'X-Frame-Options: DENY 或 SAMEORIGIN'),
            ('x-content-type-options', 'low', 'MIME 类型嗅探防护', 'X-Content-Type-Options: nosniff'),
            ('x-xss-protection', 'low', 'XSS 过滤器', 'X-XSS-Protection: 1; mode=block'),
            ('content-security-policy', 'medium', 'CSP 内容安全策略', "Content-Security-Policy: default-src 'self'"),
            ('strict-transport-security', 'medium', 'HSTS 强制 HTTPS', 'Strict-Transport-Security: max-age=31536000'),
            ('referrer-policy', 'low', 'Referrer 策略', 'Referrer-Policy: strict-origin-when-cross-origin'),
            ('permissions-policy', 'low', '权限策略', 'Permissions-Policy: geolocation=()'),
        ]
        
        for header, severity, desc, remediation in required_headers:
            if header not in h:
                vulns.append(VulnResult(
                    type='header',
                    severity=severity,
                    location=url,
                    description=f'缺少 {header.upper()} 响应头，{desc}缺失',
                    payload='',
                    remediation=f'建议添加: {remediation}',
                    confirmed=True
                ))
        
        # 检查不安全的 CORS 配置
        acao = h.get('access-control-allow-origin', '')
        if acao == '*':
            vulns.append(VulnResult(
                type='header',
                severity='medium',
                location=url,
                description='CORS 配置过于宽松，允许任意来源访问',
                payload='Access-Control-Allow-Origin: *',
                remediation='建议限制为特定域名',
                confirmed=True
            ))
        
        # 检查 Access-Control-Allow-Credentials
        if h.get('access-control-allow-credentials') == 'true' and acao == '*':
            vulns.append(VulnResult(
                type='header',
                severity='high',
                location=url,
                description='CORS 配置危险：允许任意来源携带凭证',
                payload='Access-Control-Allow-Origin: * + Access-Control-Allow-Credentials: true',
                remediation='不应同时设置 Allow-Origin: * 和 Allow-Credentials: true',
                confirmed=True
            ))
        
        return vulns
    
    def _check_info_disclosure(self, url: str, html: str, headers: Dict) -> List[VulnResult]:
        """检测信息泄露"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        
        # Server 头泄露
        server = h.get('server', '')
        if server and re.search(r'[\d.]+', server):
            vulns.append(VulnResult(
                type='sensitive_data',
                severity='info',
                location=url,
                description=f'Server 头泄露版本信息: {server}',
                remediation='建议隐藏或移除 Server 头中的版本信息',
                confirmed=True
            ))
        
        # X-Powered-By 泄露
        powered_by = h.get('x-powered-by', '')
        if powered_by:
            vulns.append(VulnResult(
                type='sensitive_data',
                severity='info',
                location=url,
                description=f'X-Powered-By 头泄露技术栈: {powered_by}',
                remediation='建议移除 X-Powered-By 响应头',
                confirmed=True
            ))
        
        # X-AspNet-Version 泄露
        aspnet_ver = h.get('x-aspnet-version', '')
        if aspnet_ver:
            vulns.append(VulnResult(
                type='sensitive_data',
                severity='low',
                location=url,
                description=f'X-AspNet-Version 头泄露 .NET 版本: {aspnet_ver}',
                remediation='在 web.config 中设置 enableVersionHeader="false"',
                confirmed=True
            ))
        
        # HTML 中的敏感信息
        sensitive_patterns = [
            # 密码泄露
            (r'(?:password|passwd|pwd)\s*[=:]\s*["\']([^"\']{3,})["\']', 'critical', '密码硬编码'),
            (r'(?:password|passwd|pwd)\s*[=:]\s*([^\s<>"\']{6,})', 'high', '可能的密码泄露'),
            # API Key 泄露
            (r'(?:api[_-]?key|apikey|api_secret)\s*[=:]\s*["\']?([a-zA-Z0-9_-]{16,})', 'critical', 'API Key 泄露'),
            # AWS 密钥
            (r'AKIA[0-9A-Z]{16}', 'critical', 'AWS Access Key 泄露'),
            (r'(?:aws[_-]?secret|secret[_-]?key)\s*[=:]\s*["\']?([a-zA-Z0-9/+=]{40})', 'critical', 'AWS Secret Key 泄露'),
            # 数据库连接串
            (r'(?:jdbc|mysql|mongodb|redis|postgresql)://[^\s<>"\']+', 'critical', '数据库连接字符串泄露'),
            (r'(?:mongodb\+srv)://[^\s<>"\']+', 'critical', 'MongoDB 连接字符串泄露'),
            # 私钥
            (r'-----BEGIN (?:RSA |DSA |EC )?PRIVATE KEY-----', 'critical', '私钥泄露'),
            # JWT Token
            (r'eyJ[a-zA-Z0-9_-]*\.eyJ[a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]*', 'high', 'JWT Token 泄露'),
            # 内网 IP
            (r'(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})', 'medium', '内网 IP 地址泄露'),
            # 邮箱
            (r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', 'low', '邮箱地址泄露'),
            # 手机号
            (r'1[3-9]\d{9}', 'low', '手机号泄露'),
            # 身份证号
            (r'\d{17}[\dXx]', 'medium', '身份证号泄露'),
            # 调试信息
            (r'(?:Traceback|stack\s*trace|Exception|Error)[\s\S]{0,200}(?:at\s+|File\s+|line\s+\d+)', 'medium', '调试/错误信息泄露'),
            # HTML 注释中的敏感信息
            (r'<!--[\s\S]*?(?:password|secret|token|key|todo|fixme|hack|bug)[\s\S]*?-->', 'low', 'HTML 注释中包含敏感信息'),
        ]
        
        for pattern, severity, desc in sensitive_patterns:
            matches = re.findall(pattern, html, re.I)
            if matches:
                match_sample = matches[0] if isinstance(matches[0], str) else matches[0][0] if matches[0] else ''
                if len(match_sample) > 50:
                    match_sample = match_sample[:50] + '...'
                vulns.append(VulnResult(
                    type='sensitive_data',
                    severity=severity,
                    location=url,
                    description=desc,
                    payload=f'发现内容: {match_sample}',
                    confirmed=False
                ))
        
        return vulns

    def _check_injection_points(self, url: str, html: str, forms: List[Dict], 
                                 inputs: List[Dict]) -> List[VulnResult]:
        """检测注入点 (XSS, SQLi, 命令注入)"""
        vulns = []
        parsed = urlparse(url)
        
        # 1. URL 参数注入点
        if parsed.query:
            params = parse_qs(parsed.query)
            for param_name, values in params.items():
                param_lower = param_name.lower()
                
                # SQL 注入高危参数
                sqli_keywords = ['id', 'uid', 'userid', 'user_id', 'pid', 'cid', 'catid', 
                                'category', 'page', 'num', 'limit', 'offset', 'order', 
                                'sort', 'where', 'table', 'column', 'field']
                if any(kw in param_lower for kw in sqli_keywords):
                    base_url = url.split('?')[0]
                    test_payload = f"{param_name}=1' OR '1'='1"
                    vulns.append(VulnResult(
                        type='sqli',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在 SQL 注入',
                        payload=f"1' OR '1'='1",
                        test_url=f"{base_url}?{test_payload}",
                        remediation='使用参数化查询，避免拼接 SQL',
                        confirmed=False
                    ))
                
                # XSS 高危参数
                xss_keywords = ['search', 'query', 'q', 'keyword', 'kw', 'name', 'title',
                               'content', 'msg', 'message', 'text', 'value', 'input',
                               'callback', 'cb', 'jsonp', 'redirect', 'url', 'link', 'goto']
                if any(kw in param_lower for kw in xss_keywords):
                    base_url = url.split('?')[0]
                    test_payload = f"{param_name}=<script>alert(1)</script>"
                    vulns.append(VulnResult(
                        type='xss',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在 XSS 漏洞',
                        payload='<script>alert(1)</script>',
                        test_url=f"{base_url}?{test_payload}",
                        remediation='对输出进行 HTML 编码',
                        confirmed=False
                    ))
                
                # 命令注入参数
                cmd_keywords = ['cmd', 'command', 'exec', 'execute', 'run', 'shell',
                               'ping', 'ip', 'host', 'hostname', 'domain']
                if any(kw in param_lower for kw in cmd_keywords):
                    base_url = url.split('?')[0]
                    test_payload = f"{param_name}=;id"
                    vulns.append(VulnResult(
                        type='rce',
                        severity='critical',
                        location=url,
                        description=f'参数 {param_name} 可能存在命令注入',
                        payload=';id 或 |id 或 `id`',
                        test_url=f"{base_url}?{test_payload}",
                        remediation='避免直接执行用户输入，使用白名单验证',
                        confirmed=False
                    ))
                
                # SSRF 参数
                ssrf_keywords = ['url', 'link', 'src', 'source', 'target', 'dest',
                                'redirect', 'uri', 'path', 'continue', 'next', 'data',
                                'reference', 'site', 'html', 'feed', 'host', 'domain']
                if any(kw in param_lower for kw in ssrf_keywords):
                    base_url = url.split('?')[0]
                    test_payload = f"{param_name}=http://127.0.0.1"
                    vulns.append(VulnResult(
                        type='ssrf',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在 SSRF 漏洞',
                        payload='http://127.0.0.1 或 http://169.254.169.254',
                        test_url=f"{base_url}?{test_payload}",
                        remediation='限制可访问的 URL 范围，使用白名单',
                        confirmed=False
                    ))
        
        # 2. 表单注入点
        for form in forms:
            action = form.get('action', url)
            method = form.get('method', 'GET').upper()
            
            for inp in form.get('inputs', []):
                inp_name = inp.get('name', '')
                inp_type = inp.get('type', 'text')
                
                if not inp_name or inp_type in ['submit', 'button', 'image', 'reset']:
                    continue
                
                inp_lower = inp_name.lower()
                
                # 表单 SQL 注入
                if any(kw in inp_lower for kw in ['id', 'user', 'name', 'login', 'email', 'pass']):
                    vulns.append(VulnResult(
                        type='sqli',
                        severity='high',
                        location=f"{url} -> 表单: {action}",
                        description=f'表单字段 {inp_name} 可能存在 SQL 注入',
                        payload=f"' OR '1'='1' -- ",
                        remediation='使用参数化查询',
                        confirmed=False
                    ))
                
                # 表单 XSS
                if inp_type in ['text', 'search', 'textarea', 'hidden']:
                    vulns.append(VulnResult(
                        type='xss',
                        severity='medium',
                        location=f"{url} -> 表单字段: {inp_name}",
                        description=f'表单字段 {inp_name} 可能存在 XSS',
                        payload='<img src=x onerror=alert(1)>',
                        remediation='对输出进行 HTML 编码',
                        confirmed=False
                    ))
        
        # 3. DOM XSS 检测
        dom_xss_patterns = [
            (r'document\.write\s*\([^)]*(?:location|document\.URL|document\.referrer)', 'DOM XSS: document.write'),
            (r'\.innerHTML\s*=\s*[^;]*(?:location|document\.URL|document\.referrer)', 'DOM XSS: innerHTML'),
            (r'eval\s*\([^)]*(?:location|document\.URL|document\.referrer)', 'DOM XSS: eval'),
            (r'(?:setTimeout|setInterval)\s*\([^)]*(?:location|document\.URL)', 'DOM XSS: setTimeout/setInterval'),
            (r'\.src\s*=\s*[^;]*(?:location|document\.URL)', 'DOM XSS: src 属性'),
            (r'\.href\s*=\s*[^;]*(?:location|document\.URL)', 'DOM XSS: href 属性'),
        ]
        
        for pattern, desc in dom_xss_patterns:
            if re.search(pattern, html, re.I):
                vulns.append(VulnResult(
                    type='xss',
                    severity='high',
                    location=url,
                    description=desc,
                    payload='检测到危险的 DOM 操作',
                    remediation='避免将用户可控数据直接写入 DOM',
                    confirmed=False
                ))
        
        return vulns
    
    def _check_csrf(self, url: str, forms: List[Dict]) -> List[VulnResult]:
        """检测 CSRF 漏洞"""
        vulns = []
        
        for form in forms:
            method = form.get('method', 'GET').upper()
            action = form.get('action', url)
            
            # 只检查 POST 表单
            if method != 'POST':
                continue
            
            # 检查是否有 CSRF Token
            has_csrf = False
            csrf_keywords = ['csrf', 'token', '_token', 'xsrf', 'authenticity', 'nonce', 
                            '__requestverificationtoken', 'antiforgery']
            
            for inp in form.get('inputs', []):
                inp_name = inp.get('name', '').lower()
                inp_type = inp.get('type', '').lower()
                
                if inp_type == 'hidden' and any(kw in inp_name for kw in csrf_keywords):
                    has_csrf = True
                    break
            
            if not has_csrf:
                # 检查是否是敏感操作表单
                sensitive_actions = ['login', 'register', 'password', 'delete', 'update',
                                    'edit', 'modify', 'change', 'submit', 'post', 'add',
                                    'create', 'remove', 'transfer', 'pay', 'order']
                
                is_sensitive = any(kw in action.lower() for kw in sensitive_actions)
                
                # 检查表单字段是否涉及敏感操作
                for inp in form.get('inputs', []):
                    inp_name = inp.get('name', '').lower()
                    if any(kw in inp_name for kw in ['password', 'email', 'phone', 'amount', 'money']):
                        is_sensitive = True
                        break
                
                severity = 'high' if is_sensitive else 'medium'
                
                vulns.append(VulnResult(
                    type='csrf',
                    severity=severity,
                    location=f"{url} -> {action}",
                    description='POST 表单缺少 CSRF Token 保护',
                    payload='可构造恶意页面诱导用户提交表单',
                    remediation='添加 CSRF Token 并在服务端验证',
                    confirmed=False
                ))
        
        return vulns

    def _check_ssrf(self, url: str, html: str, forms: List[Dict]) -> List[VulnResult]:
        """检测 SSRF 漏洞"""
        vulns = []
        
        # 检查 URL 中的 SSRF 参数（已在 injection_points 中处理）
        # 这里检查一些特殊的 SSRF 场景
        
        # 检查是否有 URL 预览/获取功能
        ssrf_indicators = [
            (r'(?:fetch|get|load|read|download|preview|view|show).*?url', 'URL 获取功能'),
            (r'(?:proxy|forward|redirect).*?(?:url|uri|link)', '代理/转发功能'),
            (r'(?:webhook|callback|notify).*?url', 'Webhook 回调功能'),
            (r'(?:import|export).*?(?:url|uri|link)', '导入/导出功能'),
        ]
        
        for pattern, desc in ssrf_indicators:
            if re.search(pattern, html, re.I):
                vulns.append(VulnResult(
                    type='ssrf',
                    severity='medium',
                    location=url,
                    description=f'检测到 {desc}，可能存在 SSRF',
                    payload='http://127.0.0.1 或 file:///etc/passwd',
                    remediation='限制可访问的协议和地址范围',
                    confirmed=False
                ))
        
        return vulns
    
    def _check_path_traversal(self, url: str) -> List[VulnResult]:
        """检测路径遍历漏洞"""
        vulns = []
        parsed = urlparse(url)
        
        if parsed.query:
            params = parse_qs(parsed.query)
            
            # 路径遍历高危参数
            path_keywords = ['file', 'path', 'filepath', 'filename', 'name', 'doc',
                            'document', 'folder', 'root', 'dir', 'directory', 'pg',
                            'page', 'template', 'tpl', 'include', 'inc', 'locate',
                            'show', 'read', 'view', 'content', 'layout', 'mod', 'module']
            
            for param_name, values in params.items():
                if any(kw in param_name.lower() for kw in path_keywords):
                    base_url = url.split('?')[0]
                    test_payload = f"{param_name}=../../../etc/passwd"
                    vulns.append(VulnResult(
                        type='path_traversal',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在路径遍历漏洞',
                        payload='../../../etc/passwd 或 ..\\..\\..\\windows\\win.ini',
                        test_url=f"{base_url}?{test_payload}",
                        remediation='对文件路径进行规范化，使用白名单验证',
                        confirmed=False
                    ))
                    
                    # LFI 检测
                    vulns.append(VulnResult(
                        type='lfi',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在本地文件包含 (LFI)',
                        payload='php://filter/convert.base64-encode/resource=index.php',
                        test_url=f"{base_url}?{param_name}=php://filter/convert.base64-encode/resource=index.php",
                        remediation='禁止用户控制文件包含路径',
                        confirmed=False
                    ))
        
        return vulns
    
    def _check_file_upload(self, url: str, forms: List[Dict]) -> List[VulnResult]:
        """检测文件上传漏洞"""
        vulns = []
        
        for form in forms:
            has_file_input = False
            
            for inp in form.get('inputs', []):
                if inp.get('type', '').lower() == 'file':
                    has_file_input = True
                    break
            
            if has_file_input:
                action = form.get('action', url)
                vulns.append(VulnResult(
                    type='rce',
                    severity='high',
                    location=f"{url} -> {action}",
                    description='检测到文件上传功能，可能存在任意文件上传漏洞',
                    payload='尝试上传 .php/.jsp/.asp 等可执行文件',
                    remediation='限制上传文件类型，检查文件内容，重命名上传文件',
                    confirmed=False
                ))
        
        return vulns
    
    def _check_cve(self, url: str, html: str, headers: Dict, 
                   tech_stack: Dict = None) -> List[VulnResult]:
        """检测已知 CVE 漏洞 - 使用完整的 CVE 数据库 (143+ 条目)"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        html_lower = html.lower()
        url_lower = url.lower()
        cookies = h.get('set-cookie', '').lower()
        server = h.get('server', '').lower()
        powered_by = h.get('x-powered-by', '').lower()
        
        # 已检测到的技术栈，避免重复报告
        detected_techs = set()
        
        # 遍历 CVE 数据库进行检测
        for tech_name, cve_list in self.cve_database.items():
            for cve_entry in cve_list:
                detected = False
                detection_method = ''
                
                # 1. 基于 pattern 检测 (HTML/URL 内容匹配)
                if 'pattern' in cve_entry:
                    pattern = cve_entry['pattern']
                    if re.search(pattern, html_lower, re.I) or re.search(pattern, url_lower, re.I):
                        detected = True
                        detection_method = 'pattern'
                
                # 2. 基于 cookie 检测
                if 'cookie' in cve_entry and not detected:
                    cookie_name = cve_entry['cookie'].lower()
                    if cookie_name in cookies:
                        detected = True
                        detection_method = 'cookie'
                
                # 3. 基于 header 检测
                if 'header' in cve_entry and not detected:
                    header_name = cve_entry['header'].lower()
                    header_pattern = cve_entry.get('pattern', '')
                    if header_name in h:
                        if header_pattern:
                            if re.search(header_pattern, h[header_name], re.I):
                                detected = True
                                detection_method = 'header'
                        else:
                            detected = True
                            detection_method = 'header'
                
                # 4. 基于版本检测 (Server/X-Powered-By)
                if 'version_lt' in cve_entry and not detected:
                    version_lt = cve_entry['version_lt']
                    # 检测 Server 头中的版本
                    if tech_name.lower() in server:
                        version_match = re.search(rf'{tech_name}/(\d+\.\d+(?:\.\d+)?)', server, re.I)
                        if version_match:
                            current_version = version_match.group(1)
                            if self._compare_versions(current_version, version_lt) < 0:
                                detected = True
                                detection_method = f'version ({current_version} < {version_lt})'
                    # 检测 X-Powered-By 头中的版本
                    if tech_name.lower() in powered_by and not detected:
                        version_match = re.search(rf'{tech_name}/(\d+\.\d+(?:\.\d+)?)', powered_by, re.I)
                        if version_match:
                            current_version = version_match.group(1)
                            if self._compare_versions(current_version, version_lt) < 0:
                                detected = True
                                detection_method = f'version ({current_version} < {version_lt})'
                
                # 如果检测到，添加漏洞
                if detected:
                    # 避免同一技术栈重复报告太多 CVE
                    tech_key = f"{tech_name}_{cve_entry['cve']}"
                    if tech_key not in detected_techs:
                        detected_techs.add(tech_key)
                        vulns.append(VulnResult(
                            type='cve',
                            severity=cve_entry['severity'],
                            location=url,
                            description=f"{cve_entry['desc']} [{detection_method}]",
                            cve_id=cve_entry['cve'],
                            remediation=f'升级 {tech_name} 到最新安全版本',
                            confirmed=False
                        ))
        
        return vulns
    
    def _compare_versions(self, v1: str, v2: str) -> int:
        """比较两个版本号，返回 -1 (v1<v2), 0 (v1==v2), 1 (v1>v2)"""
        try:
            parts1 = [int(x) for x in v1.split('.')]
            parts2 = [int(x) for x in v2.split('.')]
            # 补齐长度
            while len(parts1) < len(parts2):
                parts1.append(0)
            while len(parts2) < len(parts1):
                parts2.append(0)
            # 逐位比较
            for p1, p2 in zip(parts1, parts2):
                if p1 < p2:
                    return -1
                elif p1 > p2:
                    return 1
            return 0
        except:
            return 0

    def _check_sensitive_paths(self, url: str, html: str) -> List[VulnResult]:
        """检测敏感路径"""
        vulns = []
        url_lower = url.lower()
        
        # 敏感路径列表
        sensitive_paths = [
            # 管理后台
            ('/admin', 'medium', '管理后台'),
            ('/manager', 'medium', '管理后台'),
            ('/console', 'medium', '控制台'),
            ('/dashboard', 'low', '仪表盘'),
            ('/backend', 'medium', '后台'),
            
            # 配置文件
            ('/.git', 'critical', 'Git 仓库'),
            ('/.svn', 'critical', 'SVN 仓库'),
            ('/.env', 'critical', '环境配置文件'),
            ('/.htaccess', 'medium', 'Apache 配置'),
            ('/web.config', 'medium', 'IIS 配置'),
            ('/config.php', 'high', 'PHP 配置'),
            ('/config.inc.php', 'high', 'PHP 配置'),
            ('/database.yml', 'critical', '数据库配置'),
            ('/application.yml', 'high', 'Spring 配置'),
            ('/application.properties', 'high', 'Spring 配置'),
            
            # 备份文件
            ('.bak', 'high', '备份文件'),
            ('.old', 'medium', '旧文件'),
            ('.swp', 'medium', 'Vim 交换文件'),
            ('.sql', 'critical', 'SQL 文件'),
            ('.tar.gz', 'high', '压缩包'),
            ('.zip', 'high', '压缩包'),
            
            # 数据库管理
            ('/phpmyadmin', 'high', 'phpMyAdmin'),
            ('/adminer', 'high', 'Adminer'),
            ('/mysql', 'high', 'MySQL 管理'),
            
            # API 文档
            ('/swagger', 'medium', 'Swagger'),
            ('/swagger-ui', 'medium', 'Swagger UI'),
            ('/api-docs', 'medium', 'API 文档'),
            ('/graphql', 'medium', 'GraphQL'),
            ('/graphiql', 'medium', 'GraphiQL'),
            
            # 监控端点
            ('/actuator', 'high', 'Spring Actuator'),
            ('/actuator/health', 'low', 'Health 端点'),
            ('/actuator/env', 'critical', 'Env 端点'),
            ('/actuator/heapdump', 'critical', 'Heapdump 端点'),
            ('/druid', 'high', 'Druid 监控'),
            ('/metrics', 'medium', 'Metrics 端点'),
            ('/trace', 'high', 'Trace 端点'),
            
            # 调试页面
            ('/debug', 'high', '调试页面'),
            ('/test', 'low', '测试页面'),
            ('/phpinfo', 'high', 'PHP Info'),
            ('/info.php', 'high', 'PHP Info'),
            ('/server-status', 'medium', 'Apache Status'),
            ('/nginx_status', 'medium', 'Nginx Status'),
            
            # 日志文件
            ('/logs', 'medium', '日志目录'),
            ('/log', 'medium', '日志目录'),
            ('/error.log', 'high', '错误日志'),
            ('/access.log', 'medium', '访问日志'),
            
            # 上传目录
            ('/upload', 'low', '上传目录'),
            ('/uploads', 'low', '上传目录'),
            ('/files', 'low', '文件目录'),
            
            # 安装目录
            ('/install', 'high', '安装目录'),
            ('/setup', 'high', '安装目录'),
        ]
        
        for path, severity, desc in sensitive_paths:
            if path in url_lower:
                vulns.append(VulnResult(
                    type='sensitive_data',
                    severity=severity,
                    location=url,
                    description=f'{desc}路径暴露: {path}',
                    remediation='建议限制访问或删除敏感路径',
                    confirmed=True
                ))
        
        # 检查目录列表
        if re.search(r'Index of /|Directory listing|Parent Directory', html, re.I):
            vulns.append(VulnResult(
                type='sensitive_data',
                severity='medium',
                location=url,
                description='目录列表已开启',
                remediation='关闭目录列表功能',
                confirmed=True
            ))
        
        return vulns
    
    def _check_cookie_security(self, url: str, headers: Dict) -> List[VulnResult]:
        """检测 Cookie 安全配置"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        
        cookies = h.get('set-cookie', '')
        if not cookies:
            return vulns
        
        # 分析每个 Cookie
        cookie_list = cookies.split(',') if ',' in cookies else [cookies]
        
        for cookie in cookie_list:
            cookie_lower = cookie.lower()
            
            # 提取 Cookie 名称
            cookie_name = cookie.split('=')[0].strip() if '=' in cookie else 'unknown'
            
            # 检查敏感 Cookie 的安全属性
            sensitive_cookies = ['session', 'token', 'auth', 'login', 'user', 'admin', 'jwt']
            is_sensitive = any(kw in cookie_name.lower() for kw in sensitive_cookies)
            
            if is_sensitive:
                # 检查 HttpOnly
                if 'httponly' not in cookie_lower:
                    vulns.append(VulnResult(
                        type='header',
                        severity='medium',
                        location=url,
                        description=f'Cookie {cookie_name} 缺少 HttpOnly 属性',
                        remediation='添加 HttpOnly 属性防止 XSS 窃取 Cookie',
                        confirmed=True
                    ))
                
                # 检查 Secure (仅 HTTPS)
                if url.startswith('https://') and 'secure' not in cookie_lower:
                    vulns.append(VulnResult(
                        type='header',
                        severity='medium',
                        location=url,
                        description=f'Cookie {cookie_name} 缺少 Secure 属性',
                        remediation='添加 Secure 属性确保 Cookie 仅通过 HTTPS 传输',
                        confirmed=True
                    ))
                
                # 检查 SameSite
                if 'samesite' not in cookie_lower:
                    vulns.append(VulnResult(
                        type='header',
                        severity='low',
                        location=url,
                        description=f'Cookie {cookie_name} 缺少 SameSite 属性',
                        remediation='添加 SameSite=Strict 或 SameSite=Lax 防止 CSRF',
                        confirmed=True
                    ))
        
        return vulns


# 导出
__all__ = ['VulnRuleEngine', 'VulnResult']
