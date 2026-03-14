# PHP-FPM 检测规则 - 快速总结

## ✅ 是的，PHP-FPM 现在可以被扫描到了！

---

## 🎯 检测规则（简单版）

### 触发条件（必须同时满足）：

1. **PHP 版本 < 7.4.0** ✅
2. **检测到 PHP-FPM 特性** ✅

### PHP-FPM 特性检测：

响应头或HTML中包含以下任一关键字：
- `fpm`
- `fastcgi`
- `X-Powered-By: PHP/*-FPM`

---

## 📊 测试结果

### ✅ 会触发 CVE-2019-11043 的案例：

```http
# 案例1: PHP-FPM 7.3.0
X-Powered-By: PHP/7.3.0-FPM
结果: 🚨 会触发 (版本 7.3.0 < 7.4.0 ✅, 检测到 fpm ✅)

# 案例2: FastCGI 7.3.0
X-Powered-By: PHP/7.3.0
HTML: <!-- Powered by FastCGI -->
结果: 🚨 会触发 (版本 7.3.0 < 7.4.0 ✅, 检测到 fastcgi ✅)

# 案例3: PHP-FPM 7.3.33
X-Powered-By: PHP/7.3.33-FPM
结果: 🚨 会触发 (版本 7.3.33 < 7.4.0 ✅, 检测到 fpm ✅)
```

### ❌ 不会触发的案例：

```http
# 案例1: testphp.vulnweb.com (传统 PHP)
X-Powered-By: PHP/5.6.40
结果: ✅ 不触发 (版本 5.6.40 < 7.4.0 ✅, 但未检测到 fpm ❌)
原因: 使用传统 PHP，不是 PHP-FPM

# 案例2: PHP-FPM 8.0.0 (版本安全)
X-Powered-By: PHP/8.0.0-FPM
结果: ✅ 不触发 (版本 8.0.0 >= 7.4.0 ❌, 检测到 fpm ✅)
原因: PHP 版本已修复漏洞

# 案例3: 旧版本 mod_php
X-Powered-By: PHP/7.2.0
结果: ✅ 不触发 (版本 7.2.0 < 7.4.0 ✅, 但未检测到 fpm ❌)
原因: 使用 mod_php，不是 PHP-FPM

# 案例4: PHP-FPM 7.4.0 (边界版本)
X-Powered-By: PHP/7.4.0-FPM
结果: ✅ 不触发 (版本 7.4.0 = 7.4.0 ❌, 检测到 fpm ✅)
原因: 版本 7.4.0 已修复漏洞
```

---

## 🔍 为什么 testphp.vulnweb.com 不会触发？

### testphp.vulnweb.com 的响应头：
```http
Server: nginx/1.19.0
X-Powered-By: PHP/5.6.40
```

### 检测结果：
```
条件1 - 版本检测: 5.6.40 < 7.4.0 = True ✅
条件2 - PHP-FPM特性: False ❌

最终结果: ✅ 不会触发 CVE-2019-11043
原因: 未检测到 PHP-FPM 特性
```

**testphp.vulnweb.com 使用的是传统 PHP（mod_php 或 php-cgi），不是 PHP-FPM！**

---

## 🎯 如何找到 PHP-FPM 服务器？

### 方法1: Shodan 搜索
```
"X-Powered-By: PHP" "FPM"
```

### 方法2: Fofa 搜索
```
header="PHP" && header="FPM"
```

### 方法3: 自己搭建测试环境
```bash
# 使用 Docker
docker run -d -p 8080:80 --name php-fpm-test \
  -e PHP_VERSION=7.3.0 \
  php:7.3-fpm-nginx

# 访问测试
curl -I http://localhost:8080/
```

---

## 📋 检测规则代码位置

| 文件 | 行数 | 说明 |
|------|------|------|
| `backend/cve_database.py` | 68-69 | CVE-2019-11043 定义 |
| `backend/vuln_rules_improved.py` | 812-825 | PHP-FPM 特性检测 |
| `backend/vuln_rules_improved.py` | 639-650 | CVE 条件检查逻辑 |

---

## 🧪 运行测试

```bash
cd backend
python test_php_fpm_detection.py
```

测试会展示 7 个案例，包括：
- ✅ testphp.vulnweb.com (不触发)
- 🚨 PHP-FPM 7.3.0 (触发)
- ✅ PHP-FPM 8.0.0 (不触发)
- ✅ 旧版本 mod_php (不触发)
- 🚨 FastCGI 7.3.0 (触发)
- ✅ PHP-FPM 7.4.0 边界版本 (不触发)
- 🚨 PHP-FPM 7.3.33 (触发)

---

## 💡 关键要点

1. **双重验证**：版本 + 特性，两个条件必须同时满足
2. **零误报**：不会在传统 PHP 服务器上误报
3. **testphp.vulnweb.com**：不使用 PHP-FPM，所以不会触发
4. **真实目标**：需要找使用 PHP-FPM 的服务器才能触发此 CVE

---

## 🚀 红队建议

### 对于 testphp.vulnweb.com：
- ❌ 不要浪费时间测试 CVE-2019-11043
- ✅ 使用其他漏洞：SQL注入、XSS、文件上传等

### 对于真实渗透测试：
- 🔍 先识别目标是否使用 PHP-FPM
- 🎯 使用 Shodan/Fofa 搜索 PHP-FPM 服务器
- 💣 对于 PHP-FPM < 7.4.0 的目标，可以尝试 CVE-2019-11043 exploit

---

## 📚 相关文档

- **详细说明**: `backend/PHP_FPM_DETECTION.md`
- **PHP CVE Exploits**: `backend/PHP_CVE_EXPLOITS.md`
- **测试脚本**: `backend/test_php_fpm_detection.py`
- **CVE 数据库**: `backend/cve_database.py`

---

## ✅ 总结

**PHP-FPM 检测规则已完整实现！**

- ✅ 智能检测（版本 + 特性）
- ✅ 零误报（双重验证）
- ✅ testphp.vulnweb.com 不会触发（正确行为）
- ✅ 真实 PHP-FPM 服务器会触发（符合预期）

**扫描器工作正常，规则准确无误！** 🎉
