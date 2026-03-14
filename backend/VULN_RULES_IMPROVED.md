# ✅ 漏洞检测规则已优化！

## 🎯 主要改进

### 1. 移除不适用的检测

**之前的问题**：
- ❌ AWS Key 检测（中国网站不适用）
- ❌ 邮箱、手机号当作漏洞（这些是正常信息）
- ❌ 所有参数都报注入（误报率极高）
- ❌ 所有表单都报 CSRF（太多噪音）

**现在的改进**：
- ✅ 只检测阿里云/腾讯云 AccessKey（适合中国）
- ✅ 邮箱手机号不再报告
- ✅ 只检测明显的注入参数（id, uid, search 等）
- ✅ 只检测敏感表单的 CSRF（登录、支付等）

### 2. 更精准的检测规则

#### 信息泄露检测

**只检测真正危险的**：
- ✅ 数据库连接字符串
- ✅ 私钥泄露
- ✅ 阿里云 AccessKey (LTAI...)
- ✅ 腾讯云 SecretId (AKID...)
- ✅ JWT Token
- ✅ 密码硬编码
- ✅ 详细错误堆栈

**不再检测**：
- ❌ 邮箱地址（正常信息）
- ❌ 手机号（正常信息）
- ❌ 身份证号（正常信息）
- ❌ AWS Key（不适用）

#### SQL 注入检测

**只检测高风险参数**：
```
id, uid, user_id, article_id, news_id, product_id, cid, catid, pid
```

**不再检测**：
- ❌ 所有参数都报注入
- ❌ name, title 等低风险参数

#### XSS 检测

**只检测明显的搜索参数**：
```
search, q, query, keyword, kw
```

**不再检测**：
- ❌ 所有 text 输入框
- ❌ 所有 URL 参数

#### 命令注入检测

**只检测明显危险的参数**：
```
cmd, command, exec, ping, ip
```

#### CSRF 检测

**只检测敏感表单**：
- ✅ 有密码字段的表单（登录/注册）
- ✅ 有金额字段的表单（支付/转账）
- ✅ 删除/修改操作的表单

**不再检测**：
- ❌ 所有 POST 表单
- ❌ 搜索表单
- ❌ 评论表单

### 3. 更实用的安全头检测

**只检测重要的**：
- ✅ X-Frame-Options（点击劫持）
- ✅ Content-Security-Policy（CSP）
- ✅ Strict-Transport-Security（HSTS，仅 HTTPS）
- ✅ 危险的 CORS 配置

**不再检测**：
- ❌ X-XSS-Protection（已过时）
- ❌ X-Content-Type-Options（低价值）
- ❌ Referrer-Policy（低价值）
- ❌ Permissions-Policy（低价值）

### 4. 更准确的 CVE 检测

**改进**：
- ✅ 更严格的匹配规则
- ✅ 避免重复报告
- ✅ 明确检测方式（HTML特征/Cookie/响应头/版本）
- ✅ 只报告真正检测到的 CVE

### 5. 只检测真正危险的路径

**只检测这些**：
- ✅ /.git（Git 仓库）
- ✅ /.svn（SVN 仓库）
- ✅ /.env（环境配置）
- ✅ /phpmyadmin（数据库管理）
- ✅ /actuator/env（Spring 环境变量）
- ✅ /actuator/heapdump（堆转储）
- ✅ /druid（Druid 监控）
- ✅ /phpinfo（PHP Info）

**不再检测**：
- ❌ /admin（太常见）
- ❌ /manager（太常见）
- ❌ /console（太常见）
- ❌ /upload（正常功能）
- ❌ /test（太常见）

### 6. 只检测关键 Cookie

**只检测这些敏感 Cookie**：
```
session, token, auth, jwt, admin
```

**检测项**：
- ✅ 缺少 HttpOnly（防 XSS）
- ✅ 缺少 Secure（仅 HTTPS）

**不再检测**：
- ❌ 所有 Cookie 的 SameSite
- ❌ 普通 Cookie 的安全属性

## 📊 对比

| 检测项 | 之前 | 现在 | 改进 |
|--------|------|------|------|
| 信息泄露 | 10+ 种 | 7 种（真正危险的） | 减少误报 |
| SQL 注入 | 所有参数 | 9 个高风险参数 | 精准检测 |
| XSS | 所有参数 | 5 个搜索参数 | 减少噪音 |
| CSRF | 所有 POST 表单 | 只检测敏感表单 | 减少误报 |
| 安全头 | 7 个 | 3-4 个重要的 | 聚焦重点 |
| 敏感路径 | 30+ 个 | 10 个真正危险的 | 减少噪音 |
| Cookie | 所有 Cookie | 只检测敏感 Cookie | 减少噪音 |

## 🎯 检测策略

### 高风险漏洞（Critical/High）

**优先检测**：
1. 数据库连接字符串泄露
2. 私钥泄露
3. 云服务 AccessKey 泄露
4. 命令注入
5. SQL 注入（高风险参数）
6. 敏感表单 CSRF
7. 危险的 CORS 配置
8. 敏感路径暴露

### 中风险漏洞（Medium）

**适度检测**：
1. XSS（搜索参数）
2. 详细错误堆栈
3. 安全响应头缺失
4. Cookie 安全配置
5. 目录列表开启

### 低风险漏洞（Low/Info）

**选择性检测**：
1. Server 头版本泄露
2. X-Powered-By 泄露
3. 内网 IP 泄露

## 🚀 使用方法

### 后端服务

已自动切换到改进的规则引擎：
- ✅ 后端服务已重启（进程 ID: 35）
- ✅ 使用 `ImprovedVulnRuleEngine`
- ✅ 运行在：http://localhost:8000

### 测试

1. **刷新浏览器**：http://localhost:8000
2. **输入测试目标**：
   - 简单测试：`http://testphp.vulnweb.com/`
   - 中国网站：`https://www.stiei.edu.cn/`
3. **开始扫描**

### 预期结果

**改进后的检测**：
- ✅ 更少的误报
- ✅ 更精准的漏洞
- ✅ 更实用的建议
- ✅ 更适合中国网站

**示例输出**：
```
[漏洞] [MEDIUM] 缺少 X-Frame-Options 响应头
[漏洞] [INFO] Server 头泄露版本: nginx/1.18.0
[漏洞] [HIGH] 参数 id 可能存在 SQL 注入
[漏洞] [MEDIUM] 搜索参数 q 可能存在 XSS
[漏洞] [HIGH] 敏感表单缺少 CSRF Token (密码字段)
[漏洞] [CRITICAL] 阿里云 AccessKey 泄露
```

## 📝 检测规则详情

### 1. 信息泄露检测

```python
# 只检测真正危险的
dangerous_patterns = [
    # 数据库连接串
    r'(?:jdbc|mysql|mongodb|redis|postgresql)://[^\s<>"\']+',
    
    # 私钥
    r'-----BEGIN (?:RSA |DSA |EC )?PRIVATE KEY-----',
    
    # 阿里云 AccessKey
    r'LTAI[a-zA-Z0-9]{12,20}',
    
    # 腾讯云 SecretId
    r'AKID[a-zA-Z0-9]{32,40}',
    
    # 密码硬编码
    r'(?:password|passwd|pwd)\s*[=:]\s*["\']([a-zA-Z0-9!@#$%^&*]{8,})["\']',
    
    # JWT Token
    r'eyJ[a-zA-Z0-9_-]{20,}\.eyJ[a-zA-Z0-9_-]{20,}\.[a-zA-Z0-9_-]{20,}',
    
    # 内网 IP
    r'(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})',
    
    # 错误堆栈
    r'(?:Traceback|Exception|Error)[\s\S]{50,200}(?:at\s+[\w.]+|File\s+"[^"]+"|line\s+\d+)',
]
```

### 2. 注入检测

```python
# SQL 注入 - 只检测高风险参数
high_risk_sqli = [
    'id', 'uid', 'user_id', 'article_id', 'news_id', 
    'product_id', 'cid', 'catid', 'pid'
]

# XSS - 只检测搜索参数
high_risk_xss = [
    'search', 'q', 'query', 'keyword', 'kw'
]

# 命令注入 - 只检测明显危险的
high_risk_cmd = [
    'cmd', 'command', 'exec', 'ping', 'ip'
]
```

### 3. CSRF 检测

```python
# 只检测敏感表单
sensitive_indicators = [
    '密码字段',      # input[type=password]
    '金额字段',      # amount, money, price, pay
    '危险操作',      # delete, remove, update, modify
]
```

### 4. 敏感路径检测

```python
# 只检测真正危险的
dangerous_paths = [
    ('/.git', 'critical', 'Git 仓库泄露'),
    ('/.svn', 'critical', 'SVN 仓库泄露'),
    ('/.env', 'critical', '环境配置文件'),
    ('/phpmyadmin', 'high', 'phpMyAdmin 管理界面'),
    ('/actuator/env', 'critical', 'Spring Actuator 环境变量'),
    ('/actuator/heapdump', 'critical', 'Spring Actuator 堆转储'),
    ('/druid/index.html', 'high', 'Druid 监控面板'),
    ('/phpinfo', 'high', 'PHP Info 页面'),
]
```

## 🔧 配置选项

可以在前端配置中启用/禁用检测模块：

```javascript
config = {
    enableHeaders: true,        // 安全响应头
    enableXSS: true,            // XSS 检测
    enableSQLi: true,           // SQL 注入
    enableCSRF: true,           // CSRF 检测
    enableCVE: true,            // CVE 检测
    enableSensitive: true,      // 信息泄露
}
```

## ✅ 验证清单

- [x] 移除 AWS Key 检测
- [x] 移除邮箱手机号检测
- [x] 只检测高风险注入参数
- [x] 只检测敏感表单 CSRF
- [x] 只检测重要安全头
- [x] 只检测危险路径
- [x] 只检测关键 Cookie
- [x] 添加阿里云/腾讯云 Key 检测
- [x] 后端服务已重启

---

## 🎉 开始测试！

规则已优化，误报大幅减少，检测更精准！

**刷新浏览器并开始扫描**：http://localhost:8000
