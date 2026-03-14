"""
CVE 漏洞数据库
包含 2019-2025 年的高危漏洞，按技术栈分类
总计 100+ 个 CVE 条目
"""

# CVE 数据库 - 按技术栈分类
CVE_DATABASE = {
    # ==================== Web 服务器 ====================
    'nginx': [
        # 智能检测：只在确认模块存在时才报告
        {'version_lt': '1.25.3', 'severity': 'high', 'cve': 'CVE-2024-7347', 
         'desc': 'Nginx HTTP/3 QUIC 漏洞', 'requires': ['http3']},
        {'version_lt': '1.25.0', 'severity': 'high', 'cve': 'CVE-2023-44487', 
         'desc': 'HTTP/2 Rapid Reset 攻击', 'requires': ['http2']},
        {'version_lt': '1.22.0', 'severity': 'medium', 'cve': 'CVE-2022-41741', 
         'desc': 'Nginx mp4 模块内存损坏漏洞', 'requires': ['nginx_mp4']},
        {'version_lt': '1.20.0', 'severity': 'medium', 'cve': 'CVE-2021-23017', 
         'desc': 'Nginx DNS 解析器 1-byte 内存覆盖', 'requires': ['nginx_dns_resolver']},
        {'version_lt': '1.18.0', 'severity': 'high', 'cve': 'CVE-2019-20372', 
         'desc': 'Nginx HTTP/2 实现漏洞', 'requires': ['http2']},
        {'version_lt': '1.16.1', 'severity': 'high', 'cve': 'CVE-2019-9511', 
         'desc': 'Nginx HTTP/2 DoS', 'requires': ['http2']},
        {'version_lt': '1.16.1', 'severity': 'high', 'cve': 'CVE-2019-9513', 
         'desc': 'Nginx HTTP/2 资源耗尽', 'requires': ['http2']},
        {'version_lt': '1.16.1', 'severity': 'high', 'cve': 'CVE-2019-9516', 
         'desc': 'Nginx HTTP/2 0-length headers DoS', 'requires': ['http2']},
    ],
    
    'apache': [
        {'version_lt': '2.4.59', 'severity': 'high', 'cve': 'CVE-2024-27316', 'desc': 'Apache HTTP/2 CONTINUATION 帧 DoS'},
        {'version_lt': '2.4.58', 'severity': 'high', 'cve': 'CVE-2023-45802', 'desc': 'Apache mod_http2 内存泄露'},
        {'version_lt': '2.4.56', 'severity': 'high', 'cve': 'CVE-2023-25690', 'desc': 'Apache mod_proxy HTTP 请求走私'},
        {'version_lt': '2.4.54', 'severity': 'high', 'cve': 'CVE-2022-31813', 'desc': 'Apache mod_proxy X-Forwarded-* 头绕过'},
        {'version_lt': '2.4.52', 'severity': 'critical', 'cve': 'CVE-2021-44790', 'desc': 'Apache mod_lua 缓冲区溢出'},
        {'version_lt': '2.4.51', 'severity': 'critical', 'cve': 'CVE-2021-42013', 'desc': 'Apache 路径遍历 RCE (CVE-2021-41773 绕过)'},
        {'version_lt': '2.4.50', 'severity': 'critical', 'cve': 'CVE-2021-41773', 'desc': 'Apache 路径遍历漏洞'},
    ],
    
    'iis': [
        {'version_lt': '10.0', 'severity': 'high', 'cve': 'CVE-2022-21907', 'desc': 'IIS HTTP 协议栈 RCE'},
        {'version_lt': '10.0', 'severity': 'high', 'cve': 'CVE-2021-31166', 'desc': 'IIS HTTP.sys RCE 蠕虫级漏洞'},
    ],

    'tomcat': [
        {'version_lt': '11.0.0', 'severity': 'high', 'cve': 'CVE-2024-23672', 'desc': 'Tomcat WebSocket DoS'},
        {'version_lt': '10.1.19', 'severity': 'high', 'cve': 'CVE-2024-21733', 'desc': 'Tomcat HTTP/2 请求走私'},
        {'version_lt': '10.1.5', 'severity': 'critical', 'cve': 'CVE-2023-46589', 'desc': 'Tomcat HTTP 请求走私'},
        {'version_lt': '10.0.27', 'severity': 'high', 'cve': 'CVE-2022-42252', 'desc': 'Tomcat 请求走私'},
        {'version_lt': '9.0.68', 'severity': 'medium', 'cve': 'CVE-2022-34305', 'desc': 'Tomcat XSS 漏洞'},
        {'version_lt': '9.0.31', 'severity': 'critical', 'cve': 'CVE-2020-1938', 'desc': 'Tomcat AJP Ghostcat 文件读取/RCE'},
        {'pattern': r'tomcat|apache-coyote', 'severity': 'medium', 'cve': 'Multiple CVEs', 'desc': 'Apache Tomcat 检测到'},
    ],
    
    'jetty': [
        {'version_lt': '12.0.0', 'severity': 'high', 'cve': 'CVE-2023-44487', 'desc': 'Jetty HTTP/2 Rapid Reset DoS'},
        {'version_lt': '11.0.12', 'severity': 'high', 'cve': 'CVE-2022-2048', 'desc': 'Jetty HTTP/2 DoS'},
        {'version_lt': '10.0.12', 'severity': 'high', 'cve': 'CVE-2022-2047', 'desc': 'Jetty URI 解析漏洞'},
    ],
    
    # ==================== PHP 生态 ====================
    'php': [
        {'version_lt': '8.3.0', 'severity': 'high', 'cve': 'CVE-2024-2756', 'desc': 'PHP __Host-/__Secure- Cookie 绕过'},
        {'version_lt': '8.2.0', 'severity': 'high', 'cve': 'CVE-2023-3824', 'desc': 'PHP phar 缓冲区溢出'},
        {'version_lt': '8.1.0', 'severity': 'high', 'cve': 'CVE-2022-31629', 'desc': 'PHP Cookie 注入'},
        {'version_lt': '8.0.0', 'severity': 'high', 'cve': 'Multiple CVEs', 'desc': 'PHP 7.x 存在多个已知漏洞'},
        {'version_lt': '7.4.0', 'severity': 'critical', 'cve': 'CVE-2019-11043', 
         'desc': 'PHP-FPM 远程代码执行', 'requires': ['php_fpm']},
    ],
    
    'thinkphp': [
        {'pattern': r'thinkphp|think\\\\', 'severity': 'critical', 'cve': 'CVE-2022-47945', 'desc': 'ThinkPHP 多语言 RCE'},
        {'pattern': r'thinkphp|think\\\\', 'severity': 'critical', 'cve': 'CVE-2018-20062', 'desc': 'ThinkPHP 5.x RCE'},
    ],
    
    'laravel': [
        {'cookie': 'laravel_session', 'severity': 'high', 'cve': 'CVE-2024-29291', 'desc': 'Laravel Reverb WebSocket 认证绕过'},
        {'cookie': 'laravel_session', 'severity': 'critical', 'cve': 'CVE-2022-30778', 'desc': 'Laravel 反序列化 RCE'},
        {'cookie': 'laravel_session', 'severity': 'high', 'cve': 'CVE-2021-43617', 'desc': 'Laravel SQL 注入'},
    ],
    
    'wordpress': [
        {'pattern': r'wp-content|wp-includes', 'severity': 'critical', 'cve': 'CVE-2024-27956', 'desc': 'WordPress SQL 注入 (未认证)'},
        {'pattern': r'wp-content|wp-includes', 'severity': 'high', 'cve': 'CVE-2023-2982', 'desc': 'WordPress 认证绕过'},
        {'pattern': r'wp-content|wp-includes', 'severity': 'high', 'cve': 'CVE-2022-21661', 'desc': 'WordPress SQL 注入'},
    ],

    'drupal': [
        {'pattern': r'drupal', 'severity': 'critical', 'cve': 'CVE-2022-25277', 'desc': 'Drupal RCE'},
        {'pattern': r'drupal', 'severity': 'critical', 'cve': 'CVE-2018-7600', 'desc': 'Drupalgeddon2 RCE'},
    ],
    
    'joomla': [
        {'pattern': r'joomla|/administrator', 'severity': 'critical', 'cve': 'CVE-2023-23752', 'desc': 'Joomla 未授权信息泄露'},
        {'pattern': r'joomla|/administrator', 'severity': 'high', 'cve': 'CVE-2023-40626', 'desc': 'Joomla XSS'},
    ],
    
    # ==================== Java 生态 ====================
    'spring': [
        {'pattern': r'spring', 'severity': 'critical', 'cve': 'CVE-2024-22243', 'desc': 'Spring Web URL 解析 RCE'},
        {'pattern': r'spring', 'severity': 'critical', 'cve': 'CVE-2024-22234', 'desc': 'Spring Security 认证绕过'},
        {'pattern': r'spring', 'severity': 'critical', 'cve': 'CVE-2023-34053', 'desc': 'Spring Framework DoS'},
        {'pattern': r'spring', 'severity': 'critical', 'cve': 'CVE-2022-22965', 'desc': 'Spring4Shell RCE'},
        {'pattern': r'spring', 'severity': 'critical', 'cve': 'CVE-2022-22963', 'desc': 'Spring Cloud Function SpEL RCE'},
        {'pattern': r'spring', 'severity': 'critical', 'cve': 'CVE-2022-22947', 'desc': 'Spring Cloud Gateway RCE'},
    ],
    
    'struts': [
        {'pattern': r'struts|\.action|\.do', 'severity': 'critical', 'cve': 'CVE-2023-50164', 'desc': 'Struts2 文件上传 RCE (S2-066)'},
        {'pattern': r'struts|\.action|\.do', 'severity': 'critical', 'cve': 'CVE-2021-31805', 'desc': 'Struts2 OGNL RCE (S2-062)'},
        {'pattern': r'struts|\.action|\.do', 'severity': 'critical', 'cve': 'CVE-2020-17530', 'desc': 'Struts2 OGNL RCE (S2-061)'},
        {'pattern': r'struts|\.action|\.do', 'severity': 'critical', 'cve': 'CVE-2019-0230', 'desc': 'Struts2 OGNL RCE (S2-059)'},
        {'pattern': r'struts|\.action|\.do', 'severity': 'critical', 'cve': 'CVE-2017-5638', 'desc': 'Struts2 Jakarta RCE (S2-045)'},
    ],
    
    'shiro': [
        {'cookie': 'rememberMe', 'severity': 'critical', 'cve': 'CVE-2023-22602', 'desc': 'Shiro 认证绕过'},
        {'cookie': 'rememberMe', 'severity': 'critical', 'cve': 'CVE-2022-32532', 'desc': 'Shiro RegExPatternMatcher 绕过'},
        {'cookie': 'rememberMe', 'severity': 'critical', 'cve': 'CVE-2020-1957', 'desc': 'Shiro 路径绕过'},
        {'cookie': 'rememberMe', 'severity': 'critical', 'cve': 'CVE-2016-4437', 'desc': 'Shiro 反序列化 RCE'},
    ],
    
    'log4j': [
        {'pattern': r'log4j', 'severity': 'critical', 'cve': 'CVE-2021-45105', 'desc': 'Log4j2 DoS'},
        {'pattern': r'log4j', 'severity': 'critical', 'cve': 'CVE-2021-45046', 'desc': 'Log4j2 RCE (CVE-2021-44228 绕过)'},
        {'pattern': r'log4j', 'severity': 'critical', 'cve': 'CVE-2021-44228', 'desc': 'Log4Shell RCE'},
    ],
    
    'fastjson': [
        {'pattern': r'fastjson', 'severity': 'critical', 'cve': 'CVE-2022-25845', 'desc': 'Fastjson AutoType 绕过 RCE'},
        {'pattern': r'fastjson', 'severity': 'critical', 'cve': 'CVE-2020-26258', 'desc': 'Fastjson SSRF'},
        {'pattern': r'fastjson', 'severity': 'critical', 'cve': 'Multiple CVEs', 'desc': 'Fastjson 反序列化 RCE'},
    ],

    'weblogic': [
        {'pattern': r'weblogic', 'severity': 'critical', 'cve': 'CVE-2024-20931', 'desc': 'WebLogic T3/IIOP RCE'},
        {'pattern': r'weblogic', 'severity': 'critical', 'cve': 'CVE-2023-21839', 'desc': 'WebLogic RCE'},
        {'pattern': r'weblogic', 'severity': 'critical', 'cve': 'CVE-2023-21931', 'desc': 'WebLogic RCE'},
        {'pattern': r'weblogic', 'severity': 'critical', 'cve': 'CVE-2022-21350', 'desc': 'WebLogic RCE'},
        {'pattern': r'weblogic', 'severity': 'critical', 'cve': 'CVE-2020-14882', 'desc': 'WebLogic 未授权 RCE'},
    ],
    
    'jboss': [
        {'pattern': r'jboss|wildfly', 'severity': 'critical', 'cve': 'CVE-2017-12149', 'desc': 'JBoss 反序列化 RCE'},
        {'pattern': r'jboss|wildfly', 'severity': 'high', 'cve': 'Multiple CVEs', 'desc': 'JBoss/WildFly 检测到'},
    ],
    
    # ==================== Python 生态 ====================
    'django': [
        {'cookie': 'csrftoken', 'severity': 'high', 'cve': 'CVE-2024-27351', 'desc': 'Django ReDoS'},
        {'cookie': 'csrftoken', 'severity': 'high', 'cve': 'CVE-2023-43665', 'desc': 'Django Truncator DoS'},
        {'cookie': 'csrftoken', 'severity': 'high', 'cve': 'CVE-2023-36053', 'desc': 'Django ReDoS'},
        {'cookie': 'csrftoken', 'severity': 'critical', 'cve': 'CVE-2022-34265', 'desc': 'Django SQL 注入'},
    ],
    
    'flask': [
        {'pattern': r'flask|werkzeug', 'severity': 'high', 'cve': 'CVE-2023-30861', 'desc': 'Flask Session Cookie 伪造'},
        {'pattern': r'flask|werkzeug', 'severity': 'critical', 'cve': 'CVE-2023-25577', 'desc': 'Werkzeug 高 CPU DoS'},
    ],
    
    # ==================== Node.js 生态 ====================
    'express': [
        {'header': 'x-powered-by', 'pattern': r'Express', 'severity': 'high', 'cve': 'CVE-2024-29041', 'desc': 'Express 开放重定向'},
        {'header': 'x-powered-by', 'pattern': r'Express', 'severity': 'medium', 'cve': 'Multiple CVEs', 'desc': 'Express 检测到'},
    ],
    
    'nextjs': [
        {'pattern': r'__NEXT_DATA__|_next/static', 'severity': 'critical', 'cve': 'CVE-2024-34351', 'desc': 'Next.js SSRF'},
        {'pattern': r'__NEXT_DATA__|_next/static', 'severity': 'high', 'cve': 'CVE-2024-34350', 'desc': 'Next.js 缓存投毒'},
    ],
    
    # ==================== 中间件/数据库 ====================
    'redis': [
        {'port': 6379, 'severity': 'critical', 'cve': 'CVE-2022-0543', 'desc': 'Redis Lua 沙箱逃逸 RCE'},
        {'port': 6379, 'severity': 'critical', 'cve': 'Unauthorized Access', 'desc': 'Redis 未授权访问'},
    ],
    
    'mongodb': [
        {'port': 27017, 'severity': 'critical', 'cve': 'Unauthorized Access', 'desc': 'MongoDB 未授权访问'},
    ],
    
    'elasticsearch': [
        {'pattern': r'elasticsearch', 'severity': 'critical', 'cve': 'CVE-2021-22145', 'desc': 'Elasticsearch 信息泄露'},
        {'pattern': r'elasticsearch', 'severity': 'critical', 'cve': 'CVE-2015-1427', 'desc': 'Elasticsearch Groovy RCE'},
    ],

    'rabbitmq': [
        {'pattern': r'rabbitmq', 'severity': 'high', 'cve': 'CVE-2023-46118', 'desc': 'RabbitMQ HTTP API DoS'},
    ],
    
    'kafka': [
        {'pattern': r'kafka', 'severity': 'high', 'cve': 'CVE-2023-25194', 'desc': 'Kafka Connect RCE'},
    ],
    
    # ==================== 国产 OA/ERP ====================
    'nacos': [
        {'pattern': r'nacos', 'severity': 'critical', 'cve': 'CVE-2023-34034', 'desc': 'Nacos 认证绕过'},
        {'pattern': r'nacos', 'severity': 'critical', 'cve': 'CVE-2021-29441', 'desc': 'Nacos 认证绕过'},
    ],
    
    'zentao': [
        {'pattern': r'zentao|zentaopms', 'severity': 'critical', 'cve': 'CVE-2023-25157', 'desc': '禅道 SQL 注入'},
        {'pattern': r'zentao|zentaopms', 'severity': 'critical', 'cve': 'CVE-2022-46463', 'desc': '禅道 RCE'},
    ],
    
    'weaver': [
        {'pattern': r'ecology|e-cology|泛微', 'severity': 'critical', 'cve': 'CVE-2023-2523', 'desc': '泛微 E-Cology SQL 注入'},
        {'pattern': r'ecology|e-cology|泛微', 'severity': 'critical', 'cve': 'Multiple CVEs', 'desc': '泛微 OA RCE'},
    ],
    
    'yonyou': [
        {'pattern': r'用友|yonyou|nc\d+|u8|ufida', 'severity': 'critical', 'cve': 'CVE-2023-49070', 'desc': '用友 NC RCE'},
        {'pattern': r'用友|yonyou|nc\d+|u8|ufida', 'severity': 'critical', 'cve': 'Multiple CVEs', 'desc': '用友 NC 反序列化 RCE'},
    ],
    
    'seeyon': [
        {'pattern': r'\bseeyon\b|致远.*oa|致远.*协同|seeyon.*oa', 'severity': 'critical', 'cve': 'CVE-2023-26262', 'desc': '致远 OA 任意文件上传'},
        {'pattern': r'\bseeyon\b|致远.*oa|致远.*协同|seeyon.*oa', 'severity': 'critical', 'cve': 'Multiple CVEs', 'desc': '致远 OA RCE'},
    ],
    
    'tongda': [
        {'pattern': r'tongda|通达|TDOA', 'severity': 'critical', 'cve': 'Multiple CVEs', 'desc': '通达 OA 文件上传 RCE'},
    ],
    
    'landray': [
        {'pattern': r'landray|蓝凌|ekp', 'severity': 'critical', 'cve': 'Multiple CVEs', 'desc': '蓝凌 OA RCE'},
    ],
    
    'ruoyi': [
        {'pattern': r'ruoyi|若依', 'severity': 'critical', 'cve': 'CVE-2024-27527', 'desc': '若依 SQL 注入'},
        {'pattern': r'ruoyi|若依', 'severity': 'high', 'cve': 'Multiple CVEs', 'desc': '若依框架检测到'},
    ],
    
    # ==================== DevOps 工具 ====================
    'jenkins': [
        {'pattern': r'jenkins|hudson', 'severity': 'critical', 'cve': 'CVE-2024-23897', 'desc': 'Jenkins 任意文件读取'},
        {'pattern': r'jenkins|hudson', 'severity': 'critical', 'cve': 'CVE-2024-23898', 'desc': 'Jenkins WebSocket CSRF'},
        {'pattern': r'jenkins|hudson', 'severity': 'critical', 'cve': 'CVE-2019-1003000', 'desc': 'Jenkins RCE'},
    ],
    
    'gitlab': [
        {'pattern': r'gitlab', 'severity': 'critical', 'cve': 'CVE-2023-7028', 'desc': 'GitLab 账户接管'},
        {'pattern': r'gitlab', 'severity': 'critical', 'cve': 'CVE-2023-2825', 'desc': 'GitLab 路径遍历'},
        {'pattern': r'gitlab', 'severity': 'critical', 'cve': 'CVE-2021-22205', 'desc': 'GitLab RCE'},
    ],

    'gitea': [
        {'pattern': r'gitea', 'severity': 'critical', 'cve': 'CVE-2024-0399', 'desc': 'Gitea RCE'},
    ],
    
    'harbor': [
        {'pattern': r'harbor', 'severity': 'critical', 'cve': 'CVE-2022-46463', 'desc': 'Harbor 未授权访问'},
    ],
    
    'sonarqube': [
        {'pattern': r'sonarqube|sonar', 'severity': 'high', 'cve': 'CVE-2023-6481', 'desc': 'SonarQube 信息泄露'},
    ],
    
    'nexus': [
        {'pattern': r'nexus', 'severity': 'critical', 'cve': 'CVE-2020-10199', 'desc': 'Nexus Repository RCE'},
    ],
    
    'grafana': [
        {'pattern': r'grafana', 'severity': 'critical', 'cve': 'CVE-2024-1313', 'desc': 'Grafana 认证绕过'},
        {'pattern': r'grafana', 'severity': 'critical', 'cve': 'CVE-2023-6152', 'desc': 'Grafana 邮箱验证绕过'},
        {'pattern': r'grafana', 'severity': 'critical', 'cve': 'CVE-2021-43798', 'desc': 'Grafana 任意文件读取'},
    ],
    
    'prometheus': [
        {'pattern': r'prometheus', 'severity': 'medium', 'cve': 'CVE-2021-29622', 'desc': 'Prometheus 开放重定向'},
    ],
    
    'zabbix': [
        {'pattern': r'zabbix', 'severity': 'critical', 'cve': 'CVE-2024-22120', 'desc': 'Zabbix SQL 注入'},
        {'pattern': r'zabbix', 'severity': 'critical', 'cve': 'CVE-2022-23131', 'desc': 'Zabbix SAML SSO 认证绕过'},
    ],
    
    # ==================== 前端框架 ====================
    'jquery': [
        {'version_lt': '3.5.0', 'severity': 'medium', 'cve': 'CVE-2020-11022', 'desc': 'jQuery XSS'},
        {'version_lt': '3.0.0', 'severity': 'high', 'cve': 'CVE-2015-9251', 'desc': 'jQuery XSS'},
    ],
    
    'vue': [
        {'pattern': r'vue\.js|vue\.min\.js', 'severity': 'medium', 'cve': 'CVE-2024-6783', 'desc': 'Vue.js XSS'},
    ],
    
    'angular': [
        {'pattern': r'angular', 'severity': 'high', 'cve': 'CVE-2024-21490', 'desc': 'Angular ReDoS'},
    ],
    
    # ==================== 网络设备 ====================
    'fortinet': [
        {'pattern': r'fortinet|fortigate|fortios', 'severity': 'critical', 'cve': 'CVE-2024-21762', 'desc': 'FortiOS SSL VPN RCE'},
        {'pattern': r'fortinet|fortigate|fortios', 'severity': 'critical', 'cve': 'CVE-2023-27997', 'desc': 'FortiOS SSL VPN 堆溢出 RCE'},
        {'pattern': r'fortinet|fortigate|fortios', 'severity': 'critical', 'cve': 'CVE-2022-40684', 'desc': 'FortiOS 认证绕过'},
    ],
    
    'paloalto': [
        {'pattern': r'paloalto|pan-os', 'severity': 'critical', 'cve': 'CVE-2024-3400', 'desc': 'PAN-OS GlobalProtect RCE'},
    ],
    
    'cisco': [
        {'pattern': r'cisco', 'severity': 'critical', 'cve': 'CVE-2023-20198', 'desc': 'Cisco IOS XE Web UI RCE'},
    ],
    
    'ivanti': [
        {'pattern': r'ivanti|pulse.secure', 'severity': 'critical', 'cve': 'CVE-2024-21887', 'desc': 'Ivanti Connect Secure RCE'},
        {'pattern': r'ivanti|pulse.secure', 'severity': 'critical', 'cve': 'CVE-2023-46805', 'desc': 'Ivanti 认证绕过'},
    ],

    # ==================== 其他常见组件 ====================
    'confluence': [
        {'pattern': r'confluence|atlassian', 'severity': 'critical', 'cve': 'CVE-2023-22527', 'desc': 'Confluence RCE'},
        {'pattern': r'confluence|atlassian', 'severity': 'critical', 'cve': 'CVE-2023-22515', 'desc': 'Confluence 权限提升'},
        {'pattern': r'confluence|atlassian', 'severity': 'critical', 'cve': 'CVE-2022-26134', 'desc': 'Confluence OGNL RCE'},
    ],
    
    'jira': [
        {'pattern': r'jira|atlassian', 'severity': 'high', 'cve': 'CVE-2022-0540', 'desc': 'Jira 认证绕过'},
    ],
    
    'bitbucket': [
        {'pattern': r'bitbucket', 'severity': 'critical', 'cve': 'CVE-2022-36804', 'desc': 'Bitbucket RCE'},
    ],
    
    'vCenter': [
        {'pattern': r'vcenter|vmware', 'severity': 'critical', 'cve': 'CVE-2023-34048', 'desc': 'vCenter RCE'},
        {'pattern': r'vcenter|vmware', 'severity': 'critical', 'cve': 'CVE-2021-21985', 'desc': 'vCenter RCE'},
    ],
    
    'citrix': [
        {'pattern': r'citrix|netscaler', 'severity': 'critical', 'cve': 'CVE-2023-4966', 'desc': 'Citrix Bleed 信息泄露'},
        {'pattern': r'citrix|netscaler', 'severity': 'critical', 'cve': 'CVE-2023-3519', 'desc': 'Citrix ADC RCE'},
    ],
    
    'f5': [
        {'pattern': r'\bF5\b.*BIG-IP|BIG-IP.*\bF5\b', 'severity': 'critical', 'cve': 'CVE-2023-46747', 'desc': 'F5 BIG-IP RCE'},
        {'pattern': r'\bF5\b.*BIG-IP|BIG-IP.*\bF5\b', 'severity': 'critical', 'cve': 'CVE-2022-1388', 'desc': 'F5 BIG-IP 认证绕过 RCE'},
    ],
    
    'minio': [
        {'pattern': r'minio', 'severity': 'critical', 'cve': 'CVE-2023-28432', 'desc': 'MinIO 信息泄露'},
    ],
    
    'openssl': [
        {'pattern': r'openssl', 'severity': 'high', 'cve': 'CVE-2024-0727', 'desc': 'OpenSSL DoS'},
        {'pattern': r'openssl', 'severity': 'critical', 'cve': 'CVE-2022-3602', 'desc': 'OpenSSL X.509 缓冲区溢出'},
    ],
    
    'swagger': [
        {'pattern': r'swagger|api-docs|openapi', 'severity': 'medium', 'cve': 'Info Disclosure', 'desc': 'Swagger UI 暴露 API 文档'},
    ],
    
    'druid': [
        {'pattern': r'druid', 'severity': 'high', 'cve': 'Unauthorized Access', 'desc': 'Druid 监控页面未授权访问'},
    ],
    
    'actuator': [
        {'pattern': r'actuator|health|info|env', 'severity': 'high', 'cve': 'Info Disclosure', 'desc': 'Spring Boot Actuator 端点暴露'},
    ],
}


def get_cve_count():
    """统计 CVE 数量"""
    total = 0
    for tech, cves in CVE_DATABASE.items():
        total += len(cves)
    return total


if __name__ == '__main__':
    print(f"CVE 数据库统计:")
    print(f"=" * 50)
    total = 0
    for tech, cves in sorted(CVE_DATABASE.items()):
        count = len(cves)
        total += count
        print(f"  {tech}: {count} 条")
    print(f"=" * 50)
    print(f"总计: {total} 条 CVE")
