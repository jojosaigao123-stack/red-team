"""
改进的漏洞检测规则引擎
- 减少误报
- 更适合中国网站
- 更实用的检测规则
"""

import re
import asyncio
import aiohttp
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from urllib.parse import urlparse, parse_qs

# 导入 CVE 数据库
from cve_database import CVE_DATABASE


@dataclass
class VulnResult:
    """漏洞检测结果"""
    type: str
    severity: str
    location: str
    description: str
    payload: str = ""
    test_url: str = ""
    confirmed: bool = False
    cve_id: str = ""
    remediation: str = ""
    detected_columns: int = 0  # 检测到的列数


async def detect_sql_columns(url: str, param_name: str, original_value: str, 
                             injection_type: str = 'integer', max_columns: int = 10) -> int:
    """
    自动检测SQL查询的列数
    
    Args:
        url: 目标URL
        param_name: 参数名
        original_value: 原始参数值
        injection_type: 注入类型 ('integer' 或 'string')
        max_columns: 最大检测列数
    
    Returns:
        检测到的列数，如果失败返回0
    """
    try:
        base_url = url.split('?')[0]
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        
        # 获取正常响应的长度作为基准
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                normal_length = len(await response.text())
        
        # 方法1: UNION SELECT NULL 探测
        for col_count in range(1, max_columns + 1):
            # 构造payload
            if injection_type == 'integer':
                cols = ','.join(['NULL'] * col_count)
                payload = f"-1 UNION SELECT {cols}"
            else:
                cols = ','.join(['NULL'] * col_count)
                payload = f"' UNION SELECT {cols}--"
            
            # 构建测试URL
            test_params = []
            for k, v in params.items():
                if k == param_name:
                    test_params.append(f"{k}={payload}")
                else:
                    test_params.append(f"{k}={v[0] if v else ''}")
            test_url = f"{base_url}?{'&'.join(test_params)}"
            
            # 发送请求
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(test_url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                        text = await response.text()
                        
                        # 判断是否成功
                        # 1. 没有SQL错误
                        has_error = bool(re.search(r'SQL syntax|mysql_|warning|error', text, re.I))
                        # 2. 响应长度合理（不是错误页面）
                        is_reasonable_length = len(text) > normal_length * 0.5
                        
                        if not has_error and is_reasonable_length:
                            return col_count
            except:
                continue
        
        # 方法2: ORDER BY 探测（备用）
        for col_count in range(1, max_columns + 1):
            if injection_type == 'integer':
                payload = f"{original_value} ORDER BY {col_count}--"
            else:
                payload = f"' ORDER BY {col_count}--"
            
            test_params = []
            for k, v in params.items():
                if k == param_name:
                    test_params.append(f"{k}={payload}")
                else:
                    test_params.append(f"{k}={v[0] if v else ''}")
            test_url = f"{base_url}?{'&'.join(test_params)}"
            
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(test_url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                        text = await response.text()
                        has_error = bool(re.search(r'SQL syntax|mysql_|warning|error|unknown column', text, re.I))
                        
                        if has_error:
                            # 当前列数报错，说明上一个列数是正确的
                            return max(1, col_count - 1)
            except:
                continue
        
        return 0  # 检测失败
    except:
        return 0


class ImprovedVulnRuleEngine:
    """改进的漏洞规则检测引擎"""
    
    def __init__(self):
        self.cve_database = CVE_DATABASE
    
    def analyze(self, url: str, html: str, headers: Dict, forms: List[Dict], 
                inputs: List[Dict], tech_stack: Dict = None) -> List[VulnResult]:
        """分析页面漏洞"""
        vulns = []
        
        # 1. 安全响应头检测（高价值）
        vulns.extend(self._check_security_headers(url, headers))
        
        # 2. 真正的信息泄露（不包括邮箱手机号）
        vulns.extend(self._check_real_info_disclosure(url, html, headers))
        
        # 3. 高危注入点（只检测明显的）
        vulns.extend(self._check_high_risk_injection(url, html, forms))
        
        # 4. CSRF 检测（只检测敏感表单）
        vulns.extend(self._check_csrf_sensitive(url, forms))
        
        # 5. CVE 检测（使用数据库）
        vulns.extend(self._check_cve_accurate(url, html, headers, tech_stack))
        
        # 6. 敏感路径（只检测真正危险的）
        vulns.extend(self._check_dangerous_paths(url, html))
        
        # 7. Cookie 安全（只检测关键 Cookie）
        vulns.extend(self._check_cookie_security(url, headers))
        
        return vulns
    
    def _check_security_headers(self, url: str, headers: Dict) -> List[VulnResult]:
        """检测安全响应头 - 只检测重要的"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        
        # 只检测真正重要的安全头
        critical_headers = [
            ('x-frame-options', 'medium', '点击劫持防护', 
             'X-Frame-Options: DENY 或 SAMEORIGIN'),
            ('content-security-policy', 'low', 'CSP 内容安全策略', 
             "Content-Security-Policy: default-src 'self'"),
        ]
        
        # 只对 HTTPS 网站检查 HSTS
        if url.startswith('https://'):
            critical_headers.append(
                ('strict-transport-security', 'medium', 'HSTS 强制 HTTPS', 
                 'Strict-Transport-Security: max-age=31536000')
            )
        
        for header, severity, desc, remediation in critical_headers:
            if header not in h:
                vulns.append(VulnResult(
                    type='header',
                    severity=severity,
                    location=url,
                    description=f'缺少 {header.upper()} 响应头',
                    remediation=remediation,
                    confirmed=True
                ))
        
        # 检查危险的 CORS 配置
        acao = h.get('access-control-allow-origin', '')
        acac = h.get('access-control-allow-credentials', '')
        if acao == '*' and acac == 'true':
            vulns.append(VulnResult(
                type='header',
                severity='high',
                location=url,
                description='CORS 配置危险：允许任意来源携带凭证访问',
                payload='Access-Control-Allow-Origin: * + Allow-Credentials: true',
                remediation='不应同时设置这两个头',
                confirmed=True
            ))
        
        return vulns
    
    def _check_real_info_disclosure(self, url: str, html: str, headers: Dict) -> List[VulnResult]:
        """检测真正的信息泄露 - 不包括邮箱手机号等正常信息"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        
        # 1. Server 头泄露版本（只报告有版本号的）
        server = h.get('server', '')
        if server and re.search(r'[\d.]+', server):
            vulns.append(VulnResult(
                type='sensitive_data',
                severity='info',
                location=url,
                description=f'Server 头泄露版本: {server}',
                remediation='建议隐藏版本信息',
                confirmed=True
            ))
        
        # 2. X-Powered-By 泄露
        powered_by = h.get('x-powered-by', '')
        if powered_by:
            vulns.append(VulnResult(
                type='sensitive_data',
                severity='info',
                location=url,
                description=f'X-Powered-By 泄露技术栈: {powered_by}',
                remediation='建议移除此响应头',
                confirmed=True
            ))
        
        # 3. 真正危险的信息泄露
        dangerous_patterns = [
            # 数据库连接串（真正危险）
            (r'(?:jdbc|mysql|mongodb|redis|postgresql)://[^\s<>"\']+', 'critical', 
             '数据库连接字符串泄露'),
            
            # 私钥泄露（真正危险）
            (r'-----BEGIN (?:RSA |DSA |EC )?PRIVATE KEY-----', 'critical', 
             'RSA/DSA/EC 私钥泄露'),
            
            # 阿里云 AccessKey（适合中国网站）
            (r'LTAI[a-zA-Z0-9]{12,20}', 'critical', 
             '阿里云 AccessKey 泄露'),
            
            # 腾讯云 SecretId
            (r'AKID[a-zA-Z0-9]{32,40}', 'critical', 
             '腾讯云 SecretId 泄露'),
            
            # 密码硬编码（明显的）
            (r'(?:password|passwd|pwd)\s*[=:]\s*["\']([a-zA-Z0-9!@#$%^&*]{8,})["\']', 'high', 
             '密码硬编码'),
            
            # JWT Token
            (r'eyJ[a-zA-Z0-9_-]{20,}\.eyJ[a-zA-Z0-9_-]{20,}\.[a-zA-Z0-9_-]{20,}', 'high', 
             'JWT Token 泄露'),
            
            # 内网 IP（只报告在 HTML 中的，不报告正常的）
            (r'(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})', 'low', 
             '内网 IP 地址泄露'),
            
            # 错误堆栈（真正的调试信息）
            (r'(?:Traceback|Exception|Error)[\s\S]{50,200}(?:at\s+[\w.]+|File\s+"[^"]+"|line\s+\d+)', 'medium', 
             '详细错误堆栈泄露'),
        ]
        
        for pattern, severity, desc in dangerous_patterns:
            matches = re.findall(pattern, html, re.I)
            if matches:
                # 只取第一个匹配，避免重复
                match_sample = str(matches[0])[:50]
                if len(str(matches[0])) > 50:
                    match_sample += '...'
                
                vulns.append(VulnResult(
                    type='sensitive_data',
                    severity=severity,
                    location=url,
                    description=desc,
                    payload=f'发现: {match_sample}',
                    confirmed=False
                ))
                break  # 每种类型只报告一次
        
        return vulns
    
    def _check_high_risk_injection(self, url: str, html: str, forms: List[Dict]) -> List[VulnResult]:
        """只检测高风险的注入点 - 减少误报"""
        vulns = []
        parsed = urlparse(url)
        
        # 1. 只检测明显的 SQL 注入参数
        if parsed.query:
            params = parse_qs(parsed.query)
            
            # 只检测这些明显的 SQL 注入参数
            high_risk_sqli = ['id', 'uid', 'user_id', 'article_id', 'news_id', 
                             'product_id', 'cid', 'catid', 'pid', 'cat', 'artist']
            
            for param_name in params.keys():
                param_lower = param_name.lower()
                # 检查是否匹配高风险参数（完全匹配或包含关键词）
                is_high_risk = (param_lower in high_risk_sqli or 
                               any(risk in param_lower for risk in ['id', 'cat', 'user', 'article']))
                
                if is_high_risk:
                    base_url = url.split('?')[0]
                    
                    # 获取原始参数值
                    original_value = params[param_name][0] if params[param_name] else '1'
                    
                    # 根据原始值判断注入类型，生成多种payload
                    # 如果原始值是数字，使用数字型注入（不带引号）
                    if original_value.isdigit():
                        # 数字型注入 payload（关键：不要加引号！）
                        test_payloads = [
                            f"{original_value} OR 1=1",  # 基本测试：1 OR 1=1
                            f"{original_value} AND 1=1",  # 逻辑测试：1 AND 1=1
                            f"{original_value} OR 1=1--",  # 带注释：1 OR 1=1--
                        ]
                        
                        # UNION注入 - 1-20列自动探测
                        for col_count in range(1, 21):
                            if col_count == 1:
                                test_payloads.append(f"-1 UNION SELECT 'SQL_INJECTED'")
                            elif col_count == 2:
                                test_payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED'")
                            elif col_count == 3:
                                test_payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED',user()")
                            elif col_count == 4:
                                test_payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED',user(),database()")
                            elif col_count == 5:
                                test_payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version()")
                            else:
                                # 6-20列：填充NULL
                                cols = ['1', "'SQL_INJECTED'", 'user()', 'database()', 'version()']
                                cols.extend(['NULL'] * (col_count - 5))
                                test_payloads.append(f"-1 UNION SELECT {','.join(cols)}")
                    else:
                        # 字符型注入 payload
                        test_payloads = [
                            f"' OR '1'='1",  # 基本测试：' OR '1'='1
                            f"\" OR \"1\"=\"1",  # 双引号：" OR "1"="1
                            f"' OR 1=1--",  # 带注释：' OR 1=1--
                        ]
                        
                        # UNION注入 - 1-20列自动探测
                        for col_count in range(1, 21):
                            if col_count == 1:
                                test_payloads.append(f"' UNION SELECT 'SQL_INJECTED'--")
                            elif col_count == 2:
                                test_payloads.append(f"' UNION SELECT 1,'SQL_INJECTED'--")
                            elif col_count == 3:
                                test_payloads.append(f"' UNION SELECT 1,'SQL_INJECTED',user()--")
                            elif col_count == 4:
                                test_payloads.append(f"' UNION SELECT 1,'SQL_INJECTED',user(),database()--")
                            elif col_count == 5:
                                test_payloads.append(f"' UNION SELECT 1,'SQL_INJECTED',user(),database(),version()--")
                            else:
                                # 6-20列：填充NULL
                                cols = ['1', "'SQL_INJECTED'", 'user()', 'database()', 'version()']
                                cols.extend(['NULL'] * (col_count - 5))
                                test_payloads.append(f"' UNION SELECT {','.join(cols)}--")
                    
                    # 使用第一个 payload 作为主要测试
                    main_payload = test_payloads[0]
                    
                    # 构建测试URL
                    test_params = []
                    for k, v in params.items():
                        if k == param_name:
                            test_params.append(f"{k}={main_payload}")
                        else:
                            test_params.append(f"{k}={v[0] if v else ''}")
                    test_url = f"{base_url}?{'&'.join(test_params)}"
                    
                    # 生成简化的payload描述（只显示关键的）
                    key_payloads = [
                        test_payloads[0],  # 基本测试
                        test_payloads[2],  # 带注释
                        "UNION注入(1-20列自动探测)",  # 简化显示
                        test_payloads[5],  # 3列明显标记
                        test_payloads[7],  # 5列明显标记
                        test_payloads[12],  # 10列明显标记
                        test_payloads[22],  # 20列明显标记
                    ]
                    display_payloads = " | ".join(key_payloads)
                    
                    # 判断注入类型提示
                    injection_type = "数字型" if original_value.isdigit() else "字符型"
                    
                    vulns.append(VulnResult(
                        type='sqli',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在 SQL 注入 ({injection_type})\n包含1-20列的UNION注入探测',
                        payload=f"建议测试: {display_payloads}",
                        test_url=test_url,
                        remediation='使用参数化查询',
                        confirmed=False
                    ))
            
            # 只检测明显的 XSS 参数（扩展列表）
            high_risk_xss = ['search', 'q', 'query', 'keyword', 'kw', 'searchfor', 
                            'test', 'name', 'comment', 'message', 'text', 'content']
            
            for param_name in params.keys():
                param_lower = param_name.lower()
                is_high_risk = (param_lower in high_risk_xss or 
                               any(risk in param_lower for risk in ['search', 'query', 'keyword', 'test', 'name', 'comment']))
                
                if is_high_risk:
                    base_url = url.split('?')[0]
                    # 构建测试payload
                    test_params = []
                    for k, v in params.items():
                        if k == param_name:
                            test_params.append(f"{k}=<script>alert(1)</script>")
                        else:
                            test_params.append(f"{k}={v[0] if v else ''}")
                    test_url = f"{base_url}?{'&'.join(test_params)}"
                    
                    vulns.append(VulnResult(
                        type='xss',
                        severity='medium',
                        location=url,
                        description=f'参数 {param_name} 可能存在 XSS (跨站脚本)',
                        payload='<script>alert(1)</script> | <img src=x onerror=alert(1)> | <svg onload=alert(1)>',
                        test_url=test_url,
                        remediation='对输出进行 HTML 编码',
                        confirmed=False
                    ))
            
            # 检测路径遍历参数
            path_traversal_params = ['file', 'path', 'dir', 'folder', 'page', 'include', 
                                    'doc', 'document', 'root', 'pg', 'style', 'pdf', 
                                    'template', 'php_path', 'panel']
            
            for param_name in params.keys():
                param_lower = param_name.lower()
                is_path_param = (param_lower in path_traversal_params or 
                                any(risk in param_lower for risk in ['file', 'path', 'dir', 'page', 'include']))
                
                if is_path_param:
                    base_url = url.split('?')[0]
                    # 构建测试payload
                    test_payloads = [
                        '../../../../etc/passwd',
                        '..\\..\\..\\..\\windows\\win.ini',
                        '....//....//....//etc/passwd',
                    ]
                    test_params = []
                    for k, v in params.items():
                        if k == param_name:
                            test_params.append(f"{k}={test_payloads[0]}")
                        else:
                            test_params.append(f"{k}={v[0] if v else ''}")
                    test_url = f"{base_url}?{'&'.join(test_params)}"
                    
                    vulns.append(VulnResult(
                        type='path_traversal',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在路径遍历 (LFI)',
                        payload=' | '.join(test_payloads),
                        test_url=test_url,
                        remediation='验证和过滤文件路径，使用白名单',
                        confirmed=False
                    ))
            
            # 检测SSRF参数
            ssrf_params = ['url', 'uri', 'path', 'dest', 'redirect', 'uri', 'proxy', 
                          'api', 'callback', 'return', 'jump', 'target']
            
            for param_name in params.keys():
                param_lower = param_name.lower()
                is_ssrf_param = (param_lower in ssrf_params or 
                                any(risk in param_lower for risk in ['url', 'uri', 'redirect', 'callback']))
                
                if is_ssrf_param:
                    base_url = url.split('?')[0]
                    test_params = []
                    for k, v in params.items():
                        if k == param_name:
                            test_params.append(f"{k}=http://169.254.169.254/latest/meta-data/")
                        else:
                            test_params.append(f"{k}={v[0] if v else ''}")
                    test_url = f"{base_url}?{'&'.join(test_params)}"
                    
                    vulns.append(VulnResult(
                        type='ssrf',
                        severity='high',
                        location=url,
                        description=f'参数 {param_name} 可能存在 SSRF (服务端请求伪造)',
                        payload='http://169.254.169.254/latest/meta-data/ | http://localhost:8080',
                        test_url=test_url,
                        remediation='验证URL，使用白名单',
                        confirmed=False
                    ))
            
            # 只检测明显的命令注入参数
            high_risk_cmd = ['cmd', 'command', 'exec', 'ping', 'ip']
            
            for param_name in params.keys():
                if param_name.lower() in high_risk_cmd:
                    base_url = url.split('?')[0]
                    test_payload = f"{param_name}=;id"
                    vulns.append(VulnResult(
                        type='rce',
                        severity='critical',
                        location=url,
                        description=f'参数 {param_name} 可能存在命令注入',
                        payload=';id 或 |whoami',
                        test_url=f"{base_url}?{test_payload}",
                        remediation='禁止执行用户输入的命令',
                        confirmed=False
                    ))
        
        # 2. 检测表单中的明显注入点
        for form in forms:
            action = form.get('action', url)
            method = form.get('method', 'GET').upper()
            
            # 只检测登录表单的 SQL 注入
            has_password = False
            has_username = False
            has_file_upload = False
            has_csrf_token = False
            
            for inp in form.get('inputs', []):
                inp_name = inp.get('name', '').lower()
                inp_type = inp.get('type', '').lower()
                
                if inp_type == 'password' or 'pass' in inp_name:
                    has_password = True
                if 'user' in inp_name or 'name' in inp_name or 'email' in inp_name:
                    has_username = True
                if inp_type == 'file':
                    has_file_upload = True
                if 'csrf' in inp_name or 'token' in inp_name:
                    has_csrf_token = True
            
            # 登录表单可能存在 SQL 注入
            if has_password and has_username:
                vulns.append(VulnResult(
                    type='sqli',
                    severity='high',
                    location=f"{url} -> 登录表单",
                    description='登录表单可能存在 SQL 注入',
                    payload="username: admin' OR '1'='1' --",
                    remediation='使用参数化查询',
                    confirmed=False
                ))
            
            # 文件上传表单
            if has_file_upload:
                vulns.append(VulnResult(
                    type='file_upload',
                    severity='high',
                    location=f"{url} -> 文件上传表单",
                    description='检测到文件上传功能，可能存在任意文件上传漏洞',
                    payload='尝试上传: shell.php, shell.php.jpg, shell.php%00.jpg',
                    remediation='验证文件类型、扩展名和内容，限制上传目录权限',
                    confirmed=False
                ))
            
            # CSRF检测 - 敏感表单缺少CSRF token
            if (has_password or has_file_upload or method == 'POST') and not has_csrf_token:
                vulns.append(VulnResult(
                    type='csrf',
                    severity='medium',
                    location=f"{url} -> 表单",
                    description='敏感表单缺少 CSRF 保护',
                    payload='构造恶意页面自动提交表单',
                    remediation='添加 CSRF Token 验证',
                    confirmed=False
                ))
            
            # 检测表单中的XSS
            for inp in form.get('inputs', []):
                inp_type = inp.get('type', '').lower()
                inp_name = inp.get('name', '').lower()
                
                # 文本输入可能存在XSS
                if inp_type in ['text', 'search', 'email', ''] and inp_name not in ['csrf', 'token']:
                    vulns.append(VulnResult(
                        type='xss',
                        severity='medium',
                        location=f"{url} -> 表单输入 {inp_name}",
                        description=f'表单输入 {inp_name} 可能存在存储型 XSS',
                        payload='<script>alert(document.cookie)</script>',
                        remediation='对输出进行 HTML 编码',
                        confirmed=False
                    ))
                    break  # 只报告一次
        
        # 3. 检测 DOM XSS（只检测明显危险的）
        dangerous_dom_patterns = [
            (r'document\.write\s*\([^)]*location', 'DOM XSS: document.write(location)'),
            (r'\.innerHTML\s*=\s*[^;]*location', 'DOM XSS: innerHTML = location'),
            (r'eval\s*\([^)]*location', 'DOM XSS: eval(location)'),
        ]
        
        for pattern, desc in dangerous_dom_patterns:
            if re.search(pattern, html, re.I):
                vulns.append(VulnResult(
                    type='xss',
                    severity='high',
                    location=url,
                    description=desc,
                    payload='检测到危险的 DOM 操作',
                    remediation='避免将 location 直接写入 DOM',
                    confirmed=False
                ))
        
        # 4. 检测XXE漏洞（通过Content-Type和表单）
        # 检测XML处理端点
        if 'xml' in url.lower() or 'api' in url.lower():
            vulns.append(VulnResult(
                type='xxe',
                severity='high',
                location=url,
                description='可能存在 XML 处理端点，建议测试 XXE (XML外部实体注入)',
                payload='<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><foo>&xxe;</foo>',
                remediation='禁用外部实体解析',
                confirmed=False
            ))
        
        # 检测表单中的XML上传
        for form in forms:
            for inp in form.get('inputs', []):
                inp_name = inp.get('name', '').lower()
                if 'xml' in inp_name or 'data' in inp_name:
                    vulns.append(VulnResult(
                        type='xxe',
                        severity='high',
                        location=f"{url} -> 表单",
                        description='表单可能接受 XML 输入，建议测试 XXE',
                        payload='<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><foo>&xxe;</foo>',
                        remediation='禁用外部实体解析',
                        confirmed=False
                    ))
                    break
        
        # 5. 检测敏感文件泄露
        sensitive_patterns = [
            (r'\.git/config', 'Git 配置文件泄露'),
            (r'\.env', '环境配置文件泄露'),
            (r'phpinfo\(\)', 'phpinfo() 信息泄露'),
            (r'root:.*:/bin/', '/etc/passwd 文件泄露'),
            (r'DB_PASSWORD|database.*password', '数据库密码泄露'),
            (r'api[_-]?key|apikey|access[_-]?token', 'API密钥泄露'),
        ]
        
        for pattern, desc in sensitive_patterns:
            if re.search(pattern, html, re.I):
                vulns.append(VulnResult(
                    type='info_disclosure',
                    severity='high',
                    location=url,
                    description=desc,
                    payload='检测到敏感信息',
                    remediation='删除敏感文件或限制访问',
                    confirmed=False
                ))
        
        return vulns
    
    def _check_csrf_sensitive(self, url: str, forms: List[Dict]) -> List[VulnResult]:
        """只检测敏感表单的 CSRF"""
        vulns = []
        
        for form in forms:
            method = form.get('method', 'GET').upper()
            if method != 'POST':
                continue
            
            # 检查是否有 CSRF Token
            has_csrf = False
            csrf_keywords = ['csrf', 'token', '_token', 'xsrf', 'authenticity']
            
            for inp in form.get('inputs', []):
                inp_name = inp.get('name', '').lower()
                inp_type = inp.get('type', '').lower()
                
                if inp_type == 'hidden' and any(kw in inp_name for kw in csrf_keywords):
                    has_csrf = True
                    break
            
            if has_csrf:
                continue  # 有 CSRF Token，跳过
            
            # 只检测真正敏感的表单
            is_sensitive = False
            sensitive_indicators = []
            
            for inp in form.get('inputs', []):
                inp_name = inp.get('name', '').lower()
                inp_type = inp.get('type', '').lower()
                
                # 登录/注册表单
                if inp_type == 'password':
                    is_sensitive = True
                    sensitive_indicators.append('密码字段')
                
                # 支付/转账表单
                if any(kw in inp_name for kw in ['amount', 'money', 'price', 'pay']):
                    is_sensitive = True
                    sensitive_indicators.append('金额字段')
                
                # 删除/修改操作
                action = form.get('action', '').lower()
                if any(kw in action for kw in ['delete', 'remove', 'update', 'modify']):
                    is_sensitive = True
                    sensitive_indicators.append('危险操作')
            
            if is_sensitive:
                action = form.get('action', url)
                indicators_str = '、'.join(sensitive_indicators)
                vulns.append(VulnResult(
                    type='csrf',
                    severity='high',
                    location=f"{url} -> {action}",
                    description=f'敏感表单缺少 CSRF Token ({indicators_str})',
                    remediation='添加 CSRF Token 并在服务端验证',
                    confirmed=False
                ))
        
        return vulns
    
    def _check_cve_accurate(self, url: str, html: str, headers: Dict, 
                           tech_stack: Dict = None) -> List[VulnResult]:
        """准确的 CVE 检测 - 减少误报"""
        vulns = []
        h = {k.lower(): v for k, v in headers.items()}
        html_lower = html.lower()
        url_lower = url.lower()
        cookies = h.get('set-cookie', '').lower()
        server = h.get('server', '').lower()
        powered_by = h.get('x-powered-by', '').lower()
        
        # 调试日志
        print(f"\n[CVE检测] URL: {url}")
        print(f"[CVE检测] Server: {server}")
        print(f"[CVE检测] X-Powered-By: {powered_by}")
        print(f"[CVE检测] 响应头数量: {len(headers)}")
        print(f"[CVE检测] Cookies: {cookies[:100] if cookies else 'None'}")
        
        # ========== 智能检测：协议和模块 ==========
        detected_features = self._detect_server_features(url, headers, html)
        print(f"[CVE检测] 检测到的特性: {detected_features}")
        
        detected_cves = set()
        
        # 遍历 CVE 数据库
        for tech_name, cve_list in self.cve_database.items():
            for cve_entry in cve_list:
                cve_id = cve_entry['cve']
                
                # 避免重复报告
                if cve_id in detected_cves:
                    continue
                
                detected = False
                detection_method = ''
                
                # 1. 基于 pattern 检测（最严格 - 只检查响应头）
                if 'pattern' in cve_entry:
                    pattern = cve_entry['pattern']
                    
                    # ✅ 只检查关键响应头（避免误报）
                    key_headers = ['server', 'x-powered-by', 'x-aspnet-version', 
                                  'x-generator', 'x-drupal-cache', 'x-application']
                    for header_key in key_headers:
                        header_value = h.get(header_key, '')
                        if header_value and re.search(pattern, header_value, re.I):
                            detected = True
                            detection_method = f'{header_key}响应头'
                            break
                    
                    # ❌ 不检查URL路径（博客文章路径可能包含任何关键词）
                    # ❌ 不检查HTML内容（避免博客文章内容导致误报）
                    # ❌ 不检查完整headers字典（避免ETag等字段导致误报）
                    # 
                    # 原因：
                    # 1. URL路径：博客文章如 /archives/f5-bigip-vulnerability/ 会误报
                    # 2. HTML内容：文章讨论技术不等于使用该技术
                    # 3. 其他响应头：ETag、Date等字段可能包含任意字符
                    #
                    # CVE检测应该只依赖真实的应用特征（响应头）
                
                # 2. 基于 cookie 检测
                if 'cookie' in cve_entry and not detected:
                    cookie_name = cve_entry['cookie'].lower()
                    if cookie_name in cookies:
                        detected = True
                        detection_method = 'Cookie'
                
                # 3. 基于 header 检测
                if 'header' in cve_entry and not detected:
                    header_name = cve_entry['header'].lower()
                    if header_name in h:
                        header_value = h[header_name]
                        if 'pattern' in cve_entry:
                            if re.search(cve_entry['pattern'], header_value, re.I):
                                detected = True
                                detection_method = f'{header_name}响应头'
                        else:
                            detected = True
                            detection_method = f'{header_name}响应头'
                
                # 4. 基于版本检测（带智能条件判断）
                if 'version_lt' in cve_entry and not detected:
                    version_lt = cve_entry['version_lt']
                    
                    # 检查是否需要特定条件
                    requires = cve_entry.get('requires', [])
                    if requires:
                        # 检查所有必需条件是否满足
                        all_conditions_met = all(
                            feature in detected_features for feature in requires
                        )
                        if not all_conditions_met:
                            # 条件不满足，跳过此CVE
                            missing = [f for f in requires if f not in detected_features]
                            print(f"[CVE检测] {cve_id} 跳过 - 缺少条件: {missing}")
                            continue
                    
                    # 调试日志：版本检测
                    if tech_name.lower() == 'php':
                        print(f"[CVE检测-PHP] 检查CVE: {cve_id}, 要求版本 < {version_lt}")
                        print(f"[CVE检测-PHP] tech_name: {tech_name}, powered_by: {powered_by}")
                    
                    # 检测 Server 头
                    if tech_name.lower() in server:
                        version_match = re.search(rf'{re.escape(tech_name)}/(\d+\.\d+(?:\.\d+)?)', 
                                                 server, re.I)
                        if version_match:
                            current_version = version_match.group(1)
                            compare_result = self._compare_versions(current_version, version_lt)
                            
                            if tech_name.lower() == 'php':
                                print(f"[CVE检测-PHP] Server头匹配: {current_version} vs {version_lt}, 比较结果: {compare_result}")
                            
                            if compare_result < 0:
                                detected = True
                                detection_method = f'版本 {current_version} < {version_lt}'
                    
                    # 检测 X-Powered-By 头
                    if tech_name.lower() in powered_by and not detected:
                        version_match = re.search(rf'{re.escape(tech_name)}/(\d+\.\d+(?:\.\d+)?)', 
                                                 powered_by, re.I)
                        if version_match:
                            current_version = version_match.group(1)
                            compare_result = self._compare_versions(current_version, version_lt)
                            
                            if tech_name.lower() == 'php':
                                print(f"[CVE检测-PHP] X-Powered-By头匹配: {current_version} vs {version_lt}, 比较结果: {compare_result}")
                            
                            if compare_result < 0:
                                detected = True
                                detection_method = f'版本 {current_version} < {version_lt}'
                
                # 如果检测到，添加漏洞
                if detected:
                    detected_cves.add(cve_id)
                    
                    # 改进描述格式，包含CVE ID
                    description = f"{cve_id}: {cve_entry['desc']}"
                    
                    vulns.append(VulnResult(
                        type='cve',
                        severity=cve_entry['severity'],
                        location=url,
                        description=description,  # 包含CVE ID的描述
                        cve_id=cve_id,  # CVE ID
                        test_url=url,  # 添加测试URL，用于CVE验证
                        payload=f'检测方式: {detection_method}',  # 检测方式放在 payload
                        remediation=f'升级 {tech_name} 到安全版本',
                        confirmed=False
                    ))
        
        return vulns
    
    def _compare_versions(self, v1: str, v2: str) -> int:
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
    
    def _detect_server_features(self, url: str, headers: Dict, html: str) -> Set[str]:
        """智能检测服务器特性（协议、模块等）"""
        features = set()
        h = {k.lower(): v for k, v in headers.items()}
        html_lower = html.lower()
        
        # 1. 检测HTTP协议版本
        # 通过响应头判断
        if 'alt-svc' in h:
            alt_svc = h['alt-svc'].lower()
            if 'h3' in alt_svc or 'quic' in alt_svc:
                features.add('http3')
                print("[特性检测] 检测到 HTTP/3 (通过 Alt-Svc 头)")
            if 'h2' in alt_svc:
                features.add('http2')
                print("[特性检测] 检测到 HTTP/2 (通过 Alt-Svc 头)")
        
        # HTTP/2 特征检测
        http2_indicators = [
            ':status',  # HTTP/2 伪头
            ':method',
            ':path',
            ':scheme',
        ]
        for indicator in http2_indicators:
            if indicator in h:
                features.add('http2')
                print(f"[特性检测] 检测到 HTTP/2 (通过 {indicator} 伪头)")
                break
        
        # 2. 检测Nginx模块
        server = h.get('server', '').lower()
        
        # mp4模块检测
        if 'mp4' in html_lower or '.mp4' in url.lower():
            features.add('nginx_mp4')
            print("[特性检测] 检测到 Nginx mp4 模块")
        
        # DNS解析器检测（通过特定错误信息）
        if 'nginx' in server:
            dns_indicators = [
                'could not be resolved',
                'no resolver defined',
                'dns',
            ]
            for indicator in dns_indicators:
                if indicator in html_lower:
                    features.add('nginx_dns_resolver')
                    print("[特性检测] 检测到 Nginx DNS 解析器")
                    break
        
        # 3. 检测Apache模块
        if 'apache' in server:
            # mod_http2
            if 'http2' in features or 'h2' in h.get('upgrade', '').lower():
                features.add('apache_mod_http2')
                print("[特性检测] 检测到 Apache mod_http2")
            
            # mod_proxy
            via = h.get('via', '').lower()
            if 'proxy' in via or 'x-forwarded' in str(h):
                features.add('apache_mod_proxy')
                print("[特性检测] 检测到 Apache mod_proxy")
            
            # mod_lua
            if 'lua' in html_lower:
                features.add('apache_mod_lua')
                print("[特性检测] 检测到 Apache mod_lua")
        
        # 4. 检测Tomcat特性
        if 'tomcat' in server or 'coyote' in server:
            # WebSocket
            if 'sec-websocket' in str(h).lower() or 'websocket' in html_lower:
                features.add('tomcat_websocket')
                print("[特性检测] 检测到 Tomcat WebSocket")
            
            # HTTP/2 Connector
            if 'http2' in features:
                features.add('tomcat_http2')
                print("[特性检测] 检测到 Tomcat HTTP/2")
        
        # 5. 检测PHP-FPM（优化：更宽松的检测）
        powered_by = h.get('x-powered-by', '').lower()
        server = h.get('server', '').lower()
        
        # PHP-FPM特征检测（不再要求必须有'php'字样）
        fpm_indicators = [
            'fpm',           # 响应头或HTML中包含fpm
            'fastcgi',       # FastCGI标识
            'php-fpm',       # 明确的PHP-FPM标识
        ]
        
        # 检查响应头和HTML
        headers_str = str(h).lower()
        for indicator in fpm_indicators:
            if indicator in headers_str or indicator in html_lower:
                features.add('php_fpm')
                print(f"[特性检测] 检测到 PHP-FPM (特征: {indicator})")
                break
        
        # 额外检查：如果X-Powered-By包含php且包含fpm相关字样
        if 'php' in powered_by and ('fpm' in powered_by or 'fastcgi' in powered_by):
            features.add('php_fpm')
            print(f"[特性检测] 检测到 PHP-FPM (X-Powered-By: {powered_by})")
        
        # 额外检查：Server头包含php-fpm
        if 'php-fpm' in server or 'php_fpm' in server:
            features.add('php_fpm')
            print(f"[特性检测] 检测到 PHP-FPM (Server: {server})")
        
        return features
    
    def _check_dangerous_paths(self, url: str, html: str) -> List[VulnResult]:
        """只检测真正危险的路径"""
        vulns = []
        url_lower = url.lower()
        
        # 只检测真正危险的路径
        dangerous_paths = [
            # 配置文件（真正危险）
            ('/.git', 'critical', 'Git 仓库泄露'),
            ('/.svn', 'critical', 'SVN 仓库泄露'),
            ('/.env', 'critical', '环境配置文件'),
            ('/web.config', 'high', 'IIS 配置文件'),
            ('/config.php', 'high', 'PHP 配置文件'),
            ('/database.yml', 'critical', '数据库配置'),
            
            # 数据库管理（真正危险）
            ('/phpmyadmin', 'high', 'phpMyAdmin 管理界面'),
            ('/adminer', 'high', 'Adminer 管理界面'),
            
            # 监控端点（真正危险）
            ('/actuator/env', 'critical', 'Spring Actuator 环境变量'),
            ('/actuator/heapdump', 'critical', 'Spring Actuator 堆转储'),
            ('/druid/index.html', 'high', 'Druid 监控面板'),
            
            # 调试页面（真正危险）
            ('/phpinfo', 'high', 'PHP Info 页面'),
            ('/info.php', 'high', 'PHP Info 页面'),
        ]
        
        for path, severity, desc in dangerous_paths:
            if path in url_lower:
                vulns.append(VulnResult(
                    type='sensitive_data',
                    severity=severity,
                    location=url,
                    description=f'{desc}暴露',
                    remediation='建议限制访问或删除',
                    confirmed=True
                ))
        
        # 检查目录列表
        if re.search(r'Index of /|Directory listing for|Parent Directory', html, re.I):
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
        """只检测关键 Cookie 的安全配置"""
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
            
            # 只检测真正敏感的 Cookie
            critical_cookies = ['session', 'token', 'auth', 'jwt', 'admin']
            is_critical = any(kw in cookie_name.lower() for kw in critical_cookies)
            
            if is_critical:
                # 检查 HttpOnly（关键）
                if 'httponly' not in cookie_lower:
                    vulns.append(VulnResult(
                        type='header',
                        severity='medium',
                        location=url,
                        description=f'敏感 Cookie {cookie_name} 缺少 HttpOnly 属性',
                        remediation='添加 HttpOnly 防止 XSS 窃取',
                        confirmed=True
                    ))
                
                # 检查 Secure（仅 HTTPS）
                if url.startswith('https://') and 'secure' not in cookie_lower:
                    vulns.append(VulnResult(
                        type='header',
                        severity='medium',
                        location=url,
                        description=f'敏感 Cookie {cookie_name} 缺少 Secure 属性',
                        remediation='添加 Secure 确保仅通过 HTTPS 传输',
                        confirmed=True
                    ))
        
        return vulns


# 导出
__all__ = ['ImprovedVulnRuleEngine', 'VulnResult']
