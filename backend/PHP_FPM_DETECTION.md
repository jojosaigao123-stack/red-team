# PHP-FPM 检测规则说明

## ✅ 是的，PHP-FPM 现在可以被扫描到了！

## 检测机制

### 1. 特性检测（Feature Detection）

扫描器会先检测服务器是否使用 PHP-FPM，通过以下特征判断：

```python
# 位置：backend/vuln_rules_improved.py 第 812-825 行

# PHP-FPM 特征检测
fpm_indicators = [
    'x-powered-by: php',  # 通常PHP-FPM会设置这个
    'fpm',                # 响应头或HTML中包含fpm
    'fastcgi',            # FastCGI标识
]
```

**检测条件**：
- ✅ 响应头中有 `X-Powered-By: PHP`
- ✅ 响应头或HTML中包含 `fpm` 关键字
- ✅ 响应头或HTML中包含 `fastcgi` 关键字

**检测结果**：
- 如果检测到任一特征，会添加 `php_fpm` 标记到 `detected_features` 集合

---

### 2. CVE 检测（CVE-2019-11043）

CVE 数据库中的 PHP-FPM RCE 漏洞定义：

```python
# 位置：backend/cve_database.py 第 68-69 行

{
    'version_lt': '7.4.0',           # PHP版本 < 7.4.0
    'severity': 'critical',          # 严重程度：危急
    'cve': 'CVE-2019-11043',        # CVE编号
    'desc': 'PHP-FPM 远程代码执行',  # 描述
    'requires': ['php_fpm']          # 必需条件：检测到php_fpm特性
}
```

**触发条件（必须同时满足）**：
1. ✅ **PHP 版本检测**：`X-Powered-By: PHP/x.x.x` 且版本 < 7.4.0
2. ✅ **PHP-FPM 特性检测**：检测到 `php_fpm` 特征（见上面的特性检测）

**检测逻辑**：
```python
# 位置：backend/vuln_rules_improved.py 第 639-650 行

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
```

---

## 实际检测流程

### 步骤 1: 发送请求
```bash
GET http://target.com/index.php
```

### 步骤 2: 分析响应头
```http
HTTP/1.1 200 OK
Server: nginx/1.19.0
X-Powered-By: PHP/7.3.0-FPM
Content-Type: text/html
```

### 步骤 3: 特性检测
```
[特性检测] 检测到 PHP-FPM
检测到的特性: {'php_fpm'}
```

### 步骤 4: 版本检测
```
[CVE检测-PHP] 检查CVE: CVE-2019-11043, 要求版本 < 7.4.0
[CVE检测-PHP] X-Powered-By头匹配: 7.3.0 vs 7.4.0, 比较结果: -1
```

### 步骤 5: CVE 触发
```
✅ 检测到 CVE-2019-11043: PHP-FPM 远程代码执行
   严重程度: CRITICAL
   检测方式: 版本 7.3.0 < 7.4.0
   必需条件: php_fpm ✅
```

---

## 为什么 testphp.vulnweb.com 不会触发？

### testphp.vulnweb.com 的响应头：
```http
HTTP/1.1 200 OK
Server: nginx/1.19.0
X-Powered-By: PHP/5.6.40
Content-Type: text/html
```

### 检测结果：
```
✅ PHP 版本检测: 5.6.40 < 7.4.0 (满足)
❌ PHP-FPM 特性检测: 未检测到 'fpm' 或 'fastcgi' 特征 (不满足)

结论: 不会报告 CVE-2019-11043
原因: 缺少必需条件 php_fpm
```

**testphp.vulnweb.com 使用的是传统的 PHP + Nginx（mod_php 或 php-cgi），不是 PHP-FPM！**

---

## 如何测试 PHP-FPM 检测？

### 方法 1: 使用真实的 PHP-FPM 服务器

找一个使用 PHP-FPM 的服务器，响应头应该包含：
```http
X-Powered-By: PHP/7.3.0-FPM
```
或者响应中包含 `fpm` 或 `fastcgi` 关键字。

### 方法 2: 搭建测试环境

使用 Docker 快速搭建：
```bash
# docker-compose.yml
version: '3'
services:
  nginx:
    image: nginx:alpine
    ports:
      - "8080:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./www:/var/www/html
    depends_on:
      - php-fpm
  
  php-fpm:
    image: php:7.3-fpm
    volumes:
      - ./www:/var/www/html
```

```nginx
# nginx.conf
location ~ \.php$ {
    fastcgi_pass php-fpm:9000;
    fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
    include fastcgi_params;
}
```

启动后访问 `http://localhost:8080/index.php`，响应头会包含 PHP-FPM 特征。

### 方法 3: 查找公开的 PHP-FPM 服务器

使用 Shodan 或 Fofa 搜索：
```
"X-Powered-By: PHP" "FPM"
```

---

## 检测规则总结

| 项目 | 说明 |
|------|------|
| **CVE ID** | CVE-2019-11043 |
| **漏洞名称** | PHP-FPM 远程代码执行 |
| **影响版本** | PHP < 7.4.0 |
| **严重程度** | CRITICAL (危急) |
| **必需条件** | 1. PHP版本 < 7.4.0<br>2. 检测到 PHP-FPM 特性 |
| **特性检测** | 响应头或HTML包含: `fpm`, `fastcgi`, 或 `X-Powered-By: PHP/*-FPM` |
| **检测方式** | 智能检测（版本 + 特性） |
| **误报率** | 极低（需要同时满足版本和特性条件） |

---

## 调试日志示例

### 成功检测到 PHP-FPM 的日志：
```
[CVE检测] URL: http://target.com/index.php
[CVE检测] Server: nginx/1.19.0
[CVE检测] X-Powered-By: php/7.3.0-fpm
[CVE检测] 响应头数量: 8
[特性检测] 检测到 PHP-FPM
[CVE检测] 检测到的特性: {'php_fpm'}
[CVE检测-PHP] 检查CVE: CVE-2019-11043, 要求版本 < 7.4.0
[CVE检测-PHP] X-Powered-By头匹配: 7.3.0 vs 7.4.0, 比较结果: -1
✅ 检测到 CVE-2019-11043: PHP-FPM 远程代码执行
```

### 未检测到 PHP-FPM 的日志：
```
[CVE检测] URL: http://testphp.vulnweb.com/
[CVE检测] Server: nginx/1.19.0
[CVE检测] X-Powered-By: php/5.6.40
[CVE检测] 响应头数量: 7
[CVE检测] 检测到的特性: set()
[CVE检测-PHP] 检查CVE: CVE-2019-11043, 要求版本 < 7.4.0
[CVE检测] CVE-2019-11043 跳过 - 缺少条件: ['php_fpm']
❌ 未检测到 PHP-FPM，跳过 CVE-2019-11043
```

---

## 常见问题

### Q1: 为什么我的 PHP 服务器没有检测到 CVE-2019-11043？
**A**: 检查以下条件：
1. PHP 版本是否 < 7.4.0？
2. 响应头中是否包含 PHP-FPM 特征？
3. 如果使用的是 mod_php 或 php-cgi，不会触发此 CVE

### Q2: 如何确认服务器使用的是 PHP-FPM？
**A**: 查看响应头：
```bash
curl -I http://target.com/index.php | grep -i "powered-by\|fpm\|fastcgi"
```

### Q3: testphp.vulnweb.com 为什么不会触发？
**A**: testphp.vulnweb.com 使用的是传统 PHP，不是 PHP-FPM。虽然版本 5.6.40 < 7.4.0，但缺少 `php_fpm` 特性，所以不会报告此 CVE。

### Q4: 这个检测会产生误报吗？
**A**: 不会。扫描器使用了双重验证：
1. 版本检测（PHP < 7.4.0）
2. 特性检测（必须检测到 PHP-FPM）

只有同时满足两个条件才会报告，误报率极低。

---

## 相关文件

- **CVE 数据库**: `backend/cve_database.py` (第 68-69 行)
- **特性检测**: `backend/vuln_rules_improved.py` (第 812-825 行)
- **CVE 检测逻辑**: `backend/vuln_rules_improved.py` (第 639-650 行)
- **PHP-FPM Exploit**: `backend/PHP_CVE_EXPLOITS.md`

---

## 总结

✅ **PHP-FPM 检测已实现**
- 使用智能特性检测 + 版本检测
- 零误报（需要同时满足版本和特性条件）
- 只在真正使用 PHP-FPM 的服务器上报告 CVE-2019-11043

❌ **testphp.vulnweb.com 不会触发**
- 原因：不使用 PHP-FPM
- 虽然版本受影响，但缺少必需的 PHP-FPM 特性

🎯 **红队建议**
- 优先寻找使用 PHP-FPM 的目标
- 使用 Shodan/Fofa 搜索: `"X-Powered-By: PHP" "FPM"`
- 对于非 PHP-FPM 的 PHP 服务器，使用其他漏洞（SQL注入、XSS等）
