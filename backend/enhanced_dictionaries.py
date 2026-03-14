#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强的字典库 - 用于爆破和扫描
包含：弱密码字典、用户名字典、目录字典、文件字典、子域名字典
"""

# ============================================================================
# 弱密码字典 - 大幅扩展
# ============================================================================

WEAK_PASSWORDS = [
    # ===== 超弱密码 (Top 100) =====
    '', '123456', 'password', '123456789', '12345678', '12345', '1234567', '123123',
    'qwerty', 'abc123', 'password123', '1234567890', '111111', '000000', '888888',
    '666666', '654321', 'monkey', 'dragon', 'master', 'letmein', 'welcome',
    
    # ===== 中国常见弱密码 =====
    '123456', '111111', '000000', '888888', '666666', '123123', '654321',
    'a123456', '123456a', '5201314', '1314520', '520520', '521521',
    'woaini', 'iloveyou', 'woshishui', 'nimabi', 'caonima',
    
    # ===== 默认密码 =====
    'admin', 'root', 'password', 'pass', 'test', 'guest', 'user',
    'administrator', 'admin123', 'root123', 'test123', 'guest123',
    'admin888', 'admin666', 'admin520', 'admin123456',
    'root888', 'root666', 'root520', 'root123456',
    
    # ===== 键盘序列 =====
    'qwerty', 'qwerty123', 'qwertyuiop', 'asdfgh', 'asdfghjkl', 'zxcvbn', 'zxcvbnm',
    '1qaz2wsx', '1q2w3e4r', '1q2w3e4r5t', 'qazwsx', 'qazwsxedc', 'qwertyui',
    'asdfghjk', 'zxcvbnm', '!qaz2wsx', '!QAZ2wsx', '1qazXSW@', '1qaz@WSX',
    
    # ===== 年份相关 =====
    '2024', '2023', '2022', '2021', '2020', '2019', '2018', '2017', '2016', '2015',
    '20240101', '20230101', '20220101', '20210101', '20200101',
    
    # ===== 组合密码 (admin系列) =====
    'admin@123', 'admin#123', 'admin!123', 'Admin123', 'Admin@123', 'Admin#123',
    'admin@2024', 'admin@2023', 'admin@2022', 'admin2024', 'admin2023',
    'admin_123', 'admin.123', 'admin-123', 'admin123!', 'admin123@',
    'admin1234', 'admin12345', 'admin123456', 'admin1234567', 'admin12345678',
    
    # ===== 组合密码 (root系列) =====
    'root@123', 'root#123', 'root!123', 'Root123', 'Root@123', 'Root#123',
    'root@2024', 'root@2023', 'root@2022', 'root2024', 'root2023',
    'root_123', 'root.123', 'root-123', 'root123!', 'root123@',
    'root1234', 'root12345', 'root123456', 'root1234567', 'root12345678',
    
    # ===== 组合密码 (password系列) =====
    'password!', 'password@', 'password#', 'Password1', 'Password123', 'Password@123',
    'password1', 'password12', 'password123', 'password1234', 'password12345',
    'P@ssw0rd', 'P@ssword', 'P@ssw0rd123', 'Passw0rd', 'Passw0rd!',
    
    # ===== 组合密码 (test系列) =====
    'test123', 'test@123', 'Test123', 'test1234', 'test12345',
    'testing', 'testing123', 'test2024', 'test2023',
    
    # ===== 数字序列 =====
    '1', '12', '123', '1234', '12345', '123456', '1234567', '12345678', '123456789',
    '0', '00', '000', '0000', '00000', '000000', '0000000', '00000000',
    '1111', '2222', '3333', '4444', '5555', '6666', '7777', '8888', '9999',
    '11111', '22222', '33333', '44444', '55555', '66666', '77777', '88888', '99999',
    '111111', '222222', '333333', '444444', '555555', '666666', '777777', '888888', '999999',
    
    # ===== 字母序列 =====
    'a', 'aa', 'aaa', 'aaaa', 'aaaaa', 'aaaaaa',
    'abc', 'abcd', 'abcde', 'abcdef', 'abcdefg', 'abcdefgh',
    'ABC', 'ABCD', 'ABCDE', 'ABCDEF', 'ABCDEFG', 'ABCDEFGH',
    
    # ===== 常见单词 =====
    'welcome', 'Welcome', 'Welcome123', 'welcome123',
    'hello', 'Hello', 'Hello123', 'hello123',
    'login', 'Login', 'Login123', 'login123',
    'system', 'System', 'System123', 'system123',
    'master', 'Master', 'Master123', 'master123',
    'super', 'Super', 'Super123', 'super123',
    'secret', 'Secret', 'Secret123', 'secret123',
    'change', 'Change', 'changeme', 'ChangeMe',
    
    # ===== 品牌/产品默认密码 =====
    # Cisco
    'cisco', 'Cisco', 'cisco123', 'Cisco123',
    # Oracle
    'oracle', 'Oracle', 'oracle123', 'Oracle123', 'orcl', 'ORCL',
    # MySQL
    'mysql', 'MySQL', 'mysql123', 'MySQL123',
    # PostgreSQL
    'postgres', 'Postgres', 'postgres123', 'Postgres123',
    # MongoDB
    'mongo', 'Mongo', 'mongo123', 'Mongo123', 'mongodb', 'MongoDB',
    # Redis
    'redis', 'Redis', 'redis123', 'Redis123',
    # Tomcat
    'tomcat', 'Tomcat', 'tomcat123', 'Tomcat123', 's3cret', 'manager',
    # WebLogic
    'weblogic', 'WebLogic', 'weblogic123', 'WebLogic123',
    # Jenkins
    'jenkins', 'Jenkins', 'jenkins123', 'Jenkins123',
    # GitLab
    'gitlab', 'GitLab', 'gitlab123', 'GitLab123',
    # Nexus
    'nexus', 'Nexus', 'nexus123', 'Nexus123', 'admin123', 'nexus3',
    # Harbor
    'Harbor12345', 'harbor12345',
    # Nacos
    'nacos', 'Nacos', 'nacos123', 'Nacos123',
    # RabbitMQ
    'rabbitmq', 'RabbitMQ', 'rabbitmq123', 'RabbitMQ123',
    
    # ===== 中文拼音 =====
    'zhangsan', 'lisi', 'wangwu', 'zhaoliu', 'qianqi', 'sunba',
    'guanliyuan', 'caozuoyuan', 'yonghu', 'kehu',
    
    # ===== 特殊组合 =====
    'P@55w0rd', 'P@55word', 'Adm1n', 'Adm1n123', 'R00t', 'R00t123',
    'T3st', 'T3st123', 'Us3r', 'Us3r123',
    '!@#$%^&*', '!@#$', '!@#$%^', '!@#$%^&*()',
]

# ===== 用户名字典 - 大幅扩展 =====
COMMON_USERNAMES = [
    # 管理员账户
    'admin', 'administrator', 'root', 'superuser', 'super', 'sysadmin',
    'admin1', 'admin2', 'admin123', 'admin888', 'admin666',
    'administrator1', 'administrator2',
    
    # 系统账户
    'system', 'sys', 'sa', 'dba', 'operator', 'supervisor',
    'manager', 'webmaster', 'postmaster', 'hostmaster',
    
    # 测试账户
    'test', 'test1', 'test2', 'test123', 'testing', 'tester',
    'demo', 'demo1', 'demo2', 'demo123',
    'guest', 'guest1', 'guest2', 'guest123',
    'user', 'user1', 'user2', 'user123',
    
    # 服务账户
    'service', 'support', 'help', 'helpdesk', 'info', 'contact',
    'sales', 'marketing', 'hr', 'finance', 'it', 'dev', 'developer',
    
    # 数据库账户
    'mysql', 'postgres', 'oracle', 'mssql', 'mongodb', 'redis',
    'db', 'database', 'dbuser', 'dbadmin',
    
    # Web应用账户
    'tomcat', 'weblogic', 'jboss', 'jenkins', 'gitlab', 'nexus',
    'apache', 'nginx', 'www', 'wwwdata', 'www-data',
    
    # 中文拼音
    'guanliyuan', 'caozuoyuan', 'yonghu', 'kehu', 'ceshi',
    'zhangsan', 'lisi', 'wangwu', 'zhaoliu',
    
    # 邮箱格式
    'admin@localhost', 'root@localhost', 'test@localhost',
    'admin@example.com', 'root@example.com', 'test@example.com',
]

# ============================================================================
# 目录字典 - 大幅扩展
# ============================================================================

COMMON_DIRECTORIES = [
    # ===== 管理后台 =====
    '/admin', '/admin/', '/administrator', '/administrator/',
    '/admin/login', '/admin/index', '/admin/home', '/admin/dashboard',
    '/admin.php', '/admin.html', '/admin.jsp', '/admin.aspx',
    '/admin/admin', '/admin/login.php', '/admin/index.php',
    '/manage', '/manage/', '/manager', '/manager/',
    '/management', '/management/', '/console', '/console/',
    '/backend', '/backend/', '/backstage', '/backstage/',
    '/system', '/system/', '/sys', '/sys/',
    '/control', '/control/', '/controlpanel', '/controlpanel/',
    '/cp', '/cpanel', '/webadmin', '/sysadmin',
    
    # ===== 登录页面 =====
    '/login', '/login/', '/login.php', '/login.html', '/login.jsp', '/login.aspx',
    '/signin', '/signin/', '/signin.php', '/signin.html',
    '/auth', '/auth/', '/authentication', '/authentication/',
    '/user/login', '/account/login', '/member/login',
    '/wp-login.php', '/wp-admin',  # WordPress
    '/user', '/users', '/account', '/accounts',
    
    # ===== API接口 =====
    '/api', '/api/', '/api/v1', '/api/v2', '/api/v3',
    '/api/docs', '/api/swagger', '/api/documentation',
    '/rest', '/rest/', '/restful', '/restful/',
    '/webservice', '/webservice/', '/ws', '/ws/',
    '/graphql', '/graphql/', '/gql', '/gql/',
    
    # ===== 文档和接口文档 =====
    '/docs', '/docs/', '/doc', '/doc/', '/documentation', '/documentation/',
    '/swagger', '/swagger/', '/swagger-ui', '/swagger-ui.html',
    '/swagger-ui/', '/swagger-resources', '/v2/api-docs', '/v3/api-docs',
    '/api-docs', '/api-docs/', '/apidoc', '/apidoc/',
    '/redoc', '/redoc/', '/openapi.json', '/openapi.yaml',
    '/graphiql', '/graphql-playground',
    
    # ===== 配置文件 =====
    '/.env', '/.env.local', '/.env.production', '/.env.development',
    '/config', '/config/', '/configuration', '/configuration/',
    '/config.php', '/config.json', '/config.xml', '/config.yml', '/config.yaml',
    '/settings', '/settings/', '/setting', '/setting/',
    '/web.config', '/app.config', '/application.properties', '/application.yml',
    '/.htaccess', '/.htpasswd', '/httpd.conf', '/nginx.conf',
    
    # ===== 版本控制 =====
    '/.git', '/.git/', '/.git/config', '/.git/HEAD', '/.git/index',
    '/.svn', '/.svn/', '/.svn/entries', '/.svn/wc.db',
    '/.hg', '/.hg/', '/.bzr', '/.bzr/',
    '/CVS', '/CVS/', '/.gitignore', '/.gitmodules',
    
    # ===== 备份文件 =====
    '/backup', '/backup/', '/backups', '/backups/',
    '/bak', '/bak/', '/old', '/old/', '/temp', '/temp/', '/tmp', '/tmp/',
    '/backup.zip', '/backup.tar.gz', '/backup.sql', '/backup.tar',
    '/db_backup', '/database_backup', '/site_backup', '/www_backup',
    '/backup.rar', '/backup.7z', '/backup.bak',
    
    # ===== 上传目录 =====
    '/upload', '/upload/', '/uploads', '/uploads/',
    '/files', '/files/', '/file', '/file/',
    '/attachments', '/attachments/', '/attachment', '/attachment/',
    '/images', '/images/', '/img', '/img/', '/image', '/image/',
    '/media', '/media/', '/assets', '/assets/',
    '/static', '/static/', '/public', '/public/',
    '/resources', '/resources/', '/resource', '/resource/',
    
    # ===== 日志文件 =====
    '/logs', '/logs/', '/log', '/log/',
    '/error.log', '/access.log', '/debug.log', '/app.log',
    '/error_log', '/access_log', '/debug_log', '/app_log',
    '/log/error.log', '/log/access.log', '/logs/error.log', '/logs/access.log',
    
    # ===== 测试和开发 =====
    '/test', '/test/', '/tests', '/tests/', '/testing', '/testing/',
    '/dev', '/dev/', '/develop', '/develop/', '/development', '/development/',
    '/debug', '/debug/', '/demo', '/demo/', '/example', '/example/',
    '/phpinfo.php', '/info.php', '/test.php', '/phpinfo', '/info',
    '/probe.php', '/p.php', '/tz.php',  # 中国常见探针
    
    # ===== 安装和设置 =====
    '/install', '/install/', '/setup', '/setup/', '/installer', '/installer/',
    '/install.php', '/setup.php', '/install.html', '/setup.html',
    '/wizard', '/wizard/', '/init', '/init/', '/initialize', '/initialize/',
    
    # ===== 数据库管理 =====
    '/phpmyadmin', '/phpmyadmin/', '/pma', '/pma/',
    '/phpMyAdmin', '/phpMyAdmin/', '/PMA', '/PMA/',
    '/adminer', '/adminer/', '/adminer.php',
    '/mysql', '/mysql/', '/db', '/db/', '/database', '/database/',
    '/sql', '/sql/', '/myadmin', '/myadmin/',
    
    # ===== 监控和状态 =====
    '/status', '/status/', '/health', '/health/', '/healthcheck', '/healthcheck/',
    '/ping', '/ping/', '/monitor', '/monitor/', '/monitoring', '/monitoring/',
    '/metrics', '/metrics/', '/stats', '/stats/', '/statistics', '/statistics/',
    '/actuator', '/actuator/', '/actuator/health', '/actuator/info',
    '/actuator/env', '/actuator/metrics', '/actuator/mappings',
    
    # ===== 中间件管理 =====
    # Tomcat
    '/manager', '/manager/', '/manager/html', '/manager/status',
    '/host-manager', '/host-manager/', '/host-manager/html',
    # JBoss
    '/jmx-console', '/jmx-console/', '/web-console', '/web-console/',
    '/admin-console', '/admin-console/',
    # WebLogic
    '/console', '/console/', '/console/login',
    # Jenkins
    '/jenkins', '/jenkins/', '/jenkins/login',
    # GitLab
    '/gitlab', '/gitlab/', '/users/sign_in',
    # Nexus
    '/nexus', '/nexus/', '/nexus/service/local/status',
    # Harbor
    '/harbor', '/harbor/', '/c/login',
    # Nacos
    '/nacos', '/nacos/', '/nacos/index.html',
    # Druid
    '/druid', '/druid/', '/druid/index.html', '/druid/login.html',
    # Consul
    '/ui', '/ui/', '/v1/agent/self',
    # Elasticsearch
    '/_cluster/health', '/_cat/indices', '/_nodes',
    # Kibana
    '/app/kibana', '/app/home',
    # RabbitMQ
    '/api/overview', '/api/nodes',
    # Redis Commander
    '/redis', '/redis/',
    
    # ===== CMS特定路径 =====
    # WordPress
    '/wp-admin', '/wp-admin/', '/wp-login.php', '/wp-content', '/wp-includes',
    '/xmlrpc.php', '/wp-config.php', '/wp-config.php.bak',
    # Drupal
    '/user', '/user/', '/user/login', '/admin/config',
    # Joomla
    '/administrator', '/administrator/', '/administrator/index.php',
    # Discuz
    '/admin.php', '/uc_server', '/uc_client',
    # DedeCMS
    '/dede', '/dede/', '/plus', '/plus/',
    # Typecho
    '/admin', '/admin/', '/install.php',
    
    # ===== 其他常见路径 =====
    '/robots.txt', '/sitemap.xml', '/sitemap.xml.gz',
    '/crossdomain.xml', '/clientaccesspolicy.xml',
    '/favicon.ico', '/apple-touch-icon.png',
    '/.well-known', '/.well-known/', '/.well-known/security.txt',
    '/security.txt', '/humans.txt',
    '/readme.md', '/README.md', '/readme.txt', '/README.txt',
    '/changelog.txt', '/CHANGELOG.txt', '/license.txt', '/LICENSE.txt',
    '/version.txt', '/VERSION.txt',
]

# ============================================================================
# 敏感文件字典
# ============================================================================

SENSITIVE_FILES = [
    # 配置文件
    '.env', '.env.local', '.env.production', '.env.development', '.env.backup',
    'config.php', 'config.inc.php', 'configuration.php', 'config.json', 'config.xml',
    'config.yml', 'config.yaml', 'settings.php', 'settings.json', 'settings.xml',
    'web.config', 'app.config', 'application.properties', 'application.yml',
    'database.yml', 'database.php', 'db.php', 'db.inc.php',
    
    # 备份文件
    'backup.sql', 'backup.zip', 'backup.tar.gz', 'backup.rar', 'backup.7z',
    'database.sql', 'db.sql', 'dump.sql', 'mysql.sql', 'data.sql',
    'backup.bak', 'backup.old', 'backup.txt',
    'www.zip', 'www.tar.gz', 'www.rar', 'site.zip', 'site.tar.gz',
    
    # 版本控制
    '.git/config', '.git/HEAD', '.git/index', '.git/logs/HEAD',
    '.svn/entries', '.svn/wc.db', '.hg/requires', '.bzr/branch/branch.conf',
    
    # 日志文件
    'error.log', 'access.log', 'debug.log', 'app.log', 'application.log',
    'error_log', 'access_log', 'debug_log', 'app_log',
    
    # 密钥文件
    'id_rsa', 'id_rsa.pub', 'id_dsa', 'id_dsa.pub', 'id_ecdsa', 'id_ecdsa.pub',
    'authorized_keys', 'known_hosts', '.ssh/id_rsa', '.ssh/id_rsa.pub',
    'private.key', 'public.key', 'server.key', 'server.crt',
    
    # 数据库文件
    'database.sqlite', 'database.db', 'db.sqlite', 'db.db', 'data.db',
    
    # PHP信息
    'phpinfo.php', 'info.php', 'test.php', 'probe.php', 'p.php', 'tz.php',
    
    # 安装文件
    'install.php', 'setup.php', 'install.sql', 'install.lock',
    
    # 其他敏感文件
    'wp-config.php', 'wp-config.php.bak', 'wp-config.php.old',
    '.htaccess', '.htpasswd', 'httpd.conf', 'nginx.conf',
    'composer.json', 'composer.lock', 'package.json', 'package-lock.json',
    'yarn.lock', 'Gemfile', 'Gemfile.lock', 'requirements.txt', 'Pipfile',
]

# ============================================================================
# 子域名字典
# ============================================================================

COMMON_SUBDOMAINS = [
    # 常见服务
    'www', 'mail', 'ftp', 'smtp', 'pop', 'imap', 'webmail',
    'admin', 'administrator', 'manage', 'manager', 'management',
    'api', 'rest', 'webservice', 'ws', 'graphql',
    'test', 'testing', 'dev', 'develop', 'development', 'stage', 'staging',
    'demo', 'sandbox', 'uat', 'qa', 'preprod', 'pre', 'prod', 'production',
    
    # 基础设施
    'ns', 'ns1', 'ns2', 'ns3', 'ns4', 'dns', 'dns1', 'dns2',
    'vpn', 'remote', 'gateway', 'gw', 'proxy', 'firewall', 'fw',
    'router', 'switch', 'ap', 'wifi',
    
    # 监控和日志
    'monitor', 'monitoring', 'metrics', 'stats', 'status', 'health',
    'log', 'logs', 'logging', 'elk', 'kibana', 'grafana', 'prometheus',
    
    # 数据库
    'db', 'database', 'mysql', 'postgres', 'postgresql', 'oracle', 'mssql',
    'mongo', 'mongodb', 'redis', 'memcache', 'memcached',
    
    # 中间件
    'jenkins', 'gitlab', 'git', 'svn', 'nexus', 'artifactory', 'harbor',
    'sonar', 'sonarqube', 'jira', 'confluence', 'wiki',
    
    # CDN和静态资源
    'cdn', 'static', 'assets', 'img', 'image', 'images', 'media',
    'upload', 'uploads', 'file', 'files', 'download', 'downloads',
    
    # 移动端
    'mobile', 'm', 'wap', 'app', 'ios', 'android',
    
    # 区域
    'cn', 'us', 'eu', 'asia', 'global', 'international',
    'beijing', 'shanghai', 'guangzhou', 'shenzhen',
    
    # 其他
    'blog', 'forum', 'bbs', 'shop', 'store', 'pay', 'payment',
    'support', 'help', 'helpdesk', 'service', 'customer',
    'portal', 'dashboard', 'console', 'panel', 'cp',
]

# ============================================================================
# 获取字典的便捷函数
# ============================================================================

def get_passwords(limit: int = None) -> list:
    """获取密码字典"""
    passwords = list(dict.fromkeys(WEAK_PASSWORDS))  # 去重
    return passwords[:limit] if limit else passwords

def get_usernames(limit: int = None) -> list:
    """获取用户名字典"""
    usernames = list(dict.fromkeys(COMMON_USERNAMES))  # 去重
    return usernames[:limit] if limit else usernames

def get_directories(limit: int = None) -> list:
    """获取目录字典"""
    directories = list(dict.fromkeys(COMMON_DIRECTORIES))  # 去重
    return directories[:limit] if limit else directories

def get_files(limit: int = None) -> list:
    """获取文件字典"""
    files = list(dict.fromkeys(SENSITIVE_FILES))  # 去重
    return files[:limit] if limit else files

def get_subdomains(limit: int = None) -> list:
    """获取子域名字典"""
    subdomains = list(dict.fromkeys(COMMON_SUBDOMAINS))  # 去重
    return subdomains[:limit] if limit else subdomains

def get_all_stats() -> dict:
    """获取所有字典的统计信息"""
    return {
        'passwords': len(get_passwords()),
        'usernames': len(get_usernames()),
        'directories': len(get_directories()),
        'files': len(get_files()),
        'subdomains': len(get_subdomains()),
        'total_combinations': len(get_passwords()) * len(get_usernames())
    }


if __name__ == '__main__':
    # 打印统计信息
    stats = get_all_stats()
    print("=" * 60)
    print("增强字典库统计")
    print("=" * 60)
    print(f"弱密码数量: {stats['passwords']}")
    print(f"用户名数量: {stats['usernames']}")
    print(f"目录数量: {stats['directories']}")
    print(f"敏感文件数量: {stats['files']}")
    print(f"子域名数量: {stats['subdomains']}")
    print(f"登录爆破总组合数: {stats['total_combinations']}")
    print("=" * 60)
    
    # 打印前10个示例
    print("\n密码示例（前10个）:")
    for i, pwd in enumerate(get_passwords(10), 1):
        print(f"  {i}. {pwd}")
    
    print("\n目录示例（前10个）:")
    for i, dir in enumerate(get_directories(10), 1):
        print(f"  {i}. {dir}")
