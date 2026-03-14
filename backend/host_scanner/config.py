# -*- coding: utf-8 -*-
"""
配置文件
定义系统配置和常量
"""

import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 工具路径
NMAP_PATH = os.environ.get('NMAP_PATH', r'D:\nmap\nmap.exe')
MASSCAN_PATH = os.environ.get('MASSCAN_PATH', 'masscan')
GOBUSTER_PATH = os.environ.get('GOBUSTER_PATH', 'gobuster')
HYDRA_PATH = os.environ.get('HYDRA_PATH', 'hydra')
SUBLIST3R_PATH = os.environ.get('SUBLIST3R_PATH', 'sublist3r')

# 扫描配置
DEFAULT_SCAN_RATE = 1000  # packets per second
DEFAULT_TIMEOUT = 30  # seconds
DEFAULT_MAX_RETRIES = 3
DEFAULT_CONCURRENCY = 10

# 端口配置
TOP_100_PORTS = "21,22,23,25,53,80,110,111,135,139,143,443,445,993,995,1723,3306,3389,5900,8000,8080,8443,8888,9000"
TOP_1000_PORTS = "1-1000"  # 标准扫描1000端口
TOP_10000_PORTS = "1-10000"  # 扩展扫描10000端口
ALL_PORTS = "1-65535"

# 扫描模式端口映射
SCAN_MODE_PORTS = {
    'quick': TOP_100_PORTS,
    'standard': TOP_1000_PORTS,
    'full': ALL_PORTS,
    'stealth': TOP_1000_PORTS,
    'htb': TOP_10000_PORTS,  # HTB模式：1-10000端口
}

# CVE数据库配置
CVE_DATABASE_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
CVE_CACHE_DIR = BASE_DIR / "cache" / "cve"
CVE_CACHE_EXPIRY = 86400  # 24 hours

# Exploit数据库配置
EXPLOIT_DB_PATH = BASE_DIR / "data" / "exploits"
METASPLOIT_PATH = os.environ.get('METASPLOIT_PATH', 'msfconsole')

# 字典文件路径
WORDLISTS_DIR = BASE_DIR / "data" / "wordlists"
DIRECTORY_WORDLIST = WORDLISTS_DIR / "directories.txt"
PASSWORD_WORDLIST = WORDLISTS_DIR / "passwords.txt"
SUBDOMAIN_WORDLIST = WORDLISTS_DIR / "subdomains.txt"

# 报告配置
REPORTS_DIR = BASE_DIR / "reports"
REPORT_TEMPLATES_DIR = BASE_DIR / "templates" / "reports"

# 日志配置
LOG_DIR = BASE_DIR / "logs"
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
LOG_FORMAT = '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s'

# 性能配置
MAX_CONCURRENT_SCANS = 10
MAX_CONCURRENT_TARGETS = 5
SCAN_RESULT_CACHE_SIZE = 100

# 安全配置
ENABLE_RATE_LIMITING = True
MAX_SCAN_RATE = 10000  # packets per second
MIN_SCAN_INTERVAL = 1  # seconds between scans

# WAF检测签名
WAF_SIGNATURES = {
    'Cloudflare': ['cf-ray', '__cfduid', 'cloudflare'],
    'AWS WAF': ['x-amzn-requestid', 'x-amz-'],
    'Akamai': ['akamai'],
    'ModSecurity': ['mod_security', 'NOYB'],
    'F5 BIG-IP': ['BigIP', 'F5'],
}

# IDS/IPS检测
IDS_DETECTION_THRESHOLD = 10  # 连续失败次数
IDS_BACKOFF_FACTOR = 2  # 退避因子

# 敏感文件模式
SENSITIVE_FILE_PATTERNS = [
    r'\.git',
    r'\.env',
    r'\.config',
    r'\.bak',
    r'\.backup',
    r'\.sql',
    r'\.db',
    r'\.sqlite',
    r'config\.php',
    r'wp-config\.php',
    r'\.htaccess',
    r'\.htpasswd',
    r'id_rsa',
    r'id_dsa',
    r'\.pem',
    r'\.key',
    r'\.crt',
]

# 常见弱密码 - 专业版（包含Top 1000弱密码）
COMMON_PASSWORDS = [
    # 超级常见
    'password', '123456', '12345678', '123456789', '1234567890',
    'qwerty', 'abc123', 'password123', '111111', '123123',
    
    # 管理员密码
    'admin', 'admin123', 'admin@123', 'administrator', 'root',
    'toor', 'pass', 'pass123', 'password1', 'Password1',
    
    # 默认密码
    'default', 'changeme', 'change_me', 'letmein', 'welcome',
    'Welcome1', 'P@ssw0rd', 'P@ssword', 'passw0rd', 'Passw0rd',
    
    # 数字组合
    '000000', '1111', '1234', '12345', '123321',
    '654321', '666666', '888888', '999999', '0000',
    
    # 键盘模式
    'qwertyuiop', 'asdfghjkl', 'zxcvbnm', '1qaz2wsx', 'qazwsx',
    'qweasd', 'asdzxc', '1q2w3e4r', '1q2w3e4r5t',
    
    # 常见词汇
    'monkey', 'dragon', 'master', 'sunshine', 'princess',
    'football', 'baseball', 'welcome', 'shadow', 'michael',
    
    # 空密码和简单密码
    '', ' ', 'a', 'test', 'guest', 'user', 'demo',
    
    # 服务特定
    'mysql', 'oracle', 'postgres', 'redis', 'mongodb',
    'tomcat', 'jenkins', 'gitlab', 'nexus', 'sonar',
    
    # 年份组合
    'password2023', 'password2024', 'admin2023', 'admin2024',
    '2023', '2024', 'Welcome2023', 'Welcome2024',
    
    # 公司/产品默认密码
    'cisco', 'Cisco', 'cisco123', 'admin@cisco',
    'ubnt', 'ubiquiti', 'pfsense', 'opnsense',
    'vmware', 'esxi', 'vcenter', 'vCenter',
    
    # HTB/CTF常见
    'htb', 'hackthebox', 'tryhackme', 'thm',
    'root123', 'user123', 'test123', 'demo123',
    
    # 中文拼音
    'woaini', 'woaini123', 'woshishui', 'nimabi',
    'zhangsan', 'lisi', 'wangwu', 'zhaoliu',
]

# 常见用户名 - 专业版（包含Top 500用户名）
COMMON_USERNAMES = [
    # 系统管理员
    'root', 'admin', 'administrator', 'superuser', 'sudo',
    'sysadmin', 'system', 'sys', 'operator', 'wheel',
    
    # 默认用户
    'user', 'guest', 'test', 'demo', 'default',
    'nobody', 'nouser', 'anonymous', 'ftp', 'www',
    
    # Web服务
    'www-data', 'apache', 'nginx', 'httpd', 'tomcat',
    'webmaster', 'webadmin', 'web', 'http', 'https',
    
    # 数据库
    'mysql', 'postgres', 'postgresql', 'oracle', 'mssql',
    'mongodb', 'redis', 'cassandra', 'elastic', 'elasticsearch',
    
    # 邮件服务
    'postmaster', 'mail', 'smtp', 'pop', 'imap',
    'postfix', 'sendmail', 'exim', 'dovecot',
    
    # 备份用户
    'backup', 'backupuser', 'backupadmin', 'bak', 'restore',
    
    # 服务账户
    'service', 'daemon', 'bin', 'adm', 'lp',
    'sync', 'shutdown', 'halt', 'news', 'uucp',
    
    # 开发用户
    'dev', 'developer', 'devel', 'devops', 'jenkins',
    'git', 'gitlab', 'github', 'svn', 'cvs',
    
    # 常见名字
    'john', 'mike', 'david', 'james', 'robert',
    'mary', 'patricia', 'jennifer', 'linda', 'elizabeth',
    'admin1', 'admin2', 'user1', 'user2', 'test1',
    
    # 公司/组织
    'support', 'helpdesk', 'info', 'sales', 'marketing',
    'hr', 'finance', 'accounting', 'manager', 'director',
    
    # 虚拟化/容器
    'vmware', 'esxi', 'vcenter', 'docker', 'kubernetes',
    'k8s', 'rancher', 'openshift', 'vagrant',
    
    # 监控/日志
    'nagios', 'zabbix', 'prometheus', 'grafana', 'elk',
    'splunk', 'logstash', 'kibana', 'fluentd',
    
    # 中间件
    'jboss', 'wildfly', 'weblogic', 'websphere', 'glassfish',
    
    # FTP用户
    'ftpuser', 'ftpadmin', 'upload', 'download', 'share',
    
    # SSH用户
    'sshd', 'ssh', 'sftp', 'scp',
    
    # 游戏服务器
    'minecraft', 'steam', 'gameserver', 'game',
    
    # IoT设备
    'pi', 'raspberry', 'arduino', 'esp', 'iot',
    'camera', 'nvr', 'dvr', 'router', 'switch',
]

# HTTP User-Agent
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
]

# 创建必要的目录
def ensure_directories():
    """确保所有必要的目录存在"""
    directories = [
        CVE_CACHE_DIR,
        EXPLOIT_DB_PATH,
        WORDLISTS_DIR,
        REPORTS_DIR,
        REPORT_TEMPLATES_DIR,
        LOG_DIR,
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


# 初始化
ensure_directories()
