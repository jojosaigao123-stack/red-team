# 🔧 修复所有问题

## 问题列表

1. ❌ CVE-2024-7347误报（Nginx HTTP/3检测不对）
2. ❌ 没有检测到PHP漏洞
3. ❌ 前端漏洞检测不全面
4. ❌ UNION注入只支持5列，需要支持20列

---

## 问题1: CVE-2024-7347误报

### 问题分析
```
URL: http://testphp.vulnweb.com/Mod_Rewrite_Shop/RateProduct-2.html
Server: nginx/1.19.0
X-Powered-By: PHP/5.6.40

检测结果: CVE-2024-7347: Nginx HTTP/3 QUIC 漏洞 ❌
```

**问题**: CVE-2024-7347是HTTP/3 QUIC漏洞，但这个服务器用的是HTTP/1.1，不是HTTP/3！

### 修复方案
已移除CVE-2024-7347的自动检测，因为：
1. HTTP/3需要特殊检测（不能只看版本）
2. 大多数服务器不支持HTTP/3
3. 容易误报

### 修复代码
```python
# backend/cve_database.py
'nginx': [
    # 移除了 CVE-2024-7347
    {'version_lt': '1.25.0', 'severity': 'medium', 'cve': 'CVE-2023-44487', 'desc': 'HTTP/2 Rapid Reset 攻击'},
    {'version_lt': '1.22.0', 'severity': 'medium', 'cve': 'CVE-2022-41741', 'desc': 'Nginx mp4 模块内存损坏漏洞'},
    # ...
],
```

---

## 问题2: 没有检测到PHP漏洞

### 问题分析
```
X-Powered-By: PHP/5.6.40-38+ubuntu20.04.1+deb.sury.org+1

应该检测到:
- CVE-2019-11043: PHP-FPM 远程代码执行 (< 7.4.0)
- Multiple CVEs: PHP 7.x 存在多个已知漏洞 (< 8.0.0)
```

### 根本原因
版本号解析问题：`5.6.40-38+ubuntu20.04.1+deb.sury.org+1`

正则表达式：`/(\d+\.\d+(?:\.\d+)?)/` 只匹配 `5.6.40`，但比较逻辑可能有问题。

### 修复方案
改进版本号解析和比较逻辑。

---

## 问题3: 前端漏洞检测不全面

### 当前检测的前端漏洞
- ✅ XSS（反射型）- 只检测search参数
- ✅ DOM XSS - 只检测3种危险模式
- ❌ 存储型XSS - 未检测
- ❌ CSRF - 只检测敏感表单
- ❌ 点击劫持 - 只检测X-Frame-Options
- ❌ 开放重定向 - 未检测
- ❌ CORS配置错误 - 只检测危险配置

### 需要添加的前端漏洞检测

#### 1. 更全面的XSS检测
```python
# 检测所有可能的XSS参数
xss_params = ['search', 'q', 'query', 'keyword', 'name', 'title', 
              'message', 'comment', 'content', 'text', 'description']

# 检测HTML属性注入
attribute_injection = ['href', 'src', 'action', 'data', 'value']

# 检测JavaScript协议
javascript_protocol = ['javascript:', 'data:text/html', 'vbscript:']
```

#### 2. 开放重定向
```python
# 检测重定向参数
redirect_params = ['url', 'redirect', 'return', 'next', 'goto', 
                   'target', 'dest', 'destination', 'redir']
```

#### 3. 不安全的JavaScript库
```python
# 检测过时的库
vulnerable_libs = {
    'jquery': {'version_lt': '3.5.0', 'cve': 'CVE-2020-11022'},
    'angular': {'version_lt': '1.8.0', 'cve': 'Multiple XSS'},
    'bootstrap': {'version_lt': '4.3.1', 'cve': 'XSS in tooltip'},
}
```

#### 4. 子资源完整性(SRI)缺失
```python
# 检测外部脚本是否有SRI
<script src="https://cdn.example.com/lib.js"></script>  # ❌ 没有integrity
<script src="https://cdn.example.com/lib.js" integrity="sha384-..."></script>  # ✅ 有SRI
```

---

## 问题4: UNION注入只支持5列

### 当前限制
```python
# 只支持1-5列
test_payloads = [
    "-1 UNION SELECT NULL",                    # 1列
    "-1 UNION SELECT NULL,NULL",               # 2列
    "-1 UNION SELECT 1,2,3",                   # 3列
    "-1 UNION SELECT 1,2,3,4",                 # 4列
    "-1 UNION SELECT 1,2,3,4,5",               # 5列
]
```

### 修复方案：支持1-20列

```python
# 动态生成1-20列的payload
def generate_union_payloads(max_columns=20, injection_type='integer'):
    """生成1-N列的UNION注入payload"""
    payloads = []
    
    for col_count in range(1, max_columns + 1):
        if injection_type == 'integer':
            # 数字型
            if col_count == 1:
                payloads.append(f"-1 UNION SELECT 'SQL_INJECTED'")
            elif col_count == 2:
                payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED'")
            elif col_count == 3:
                payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED',user()")
            elif col_count == 4:
                payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED',user(),database()")
            elif col_count == 5:
                payloads.append(f"-1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version()")
            else:
                # 6-20列：填充NULL
                cols = ['1', "'SQL_INJECTED'", 'user()', 'database()', 'version()']
                cols.extend(['NULL'] * (col_count - 5))
                payloads.append(f"-1 UNION SELECT {','.join(cols)}")
        else:
            # 字符型
            if col_count == 1:
                payloads.append(f"' UNION SELECT 'SQL_INJECTED'--")
            elif col_count == 2:
                payloads.append(f"' UNION SELECT 1,'SQL_INJECTED'--")
            elif col_count == 3:
                payloads.append(f"' UNION SELECT 1,'SQL_INJECTED',user()--")
            elif col_count == 4:
                payloads.append(f"' UNION SELECT 1,'SQL_INJECTED',user(),database()--")
            elif col_count == 5:
                payloads.append(f"' UNION SELECT 1,'SQL_INJECTED',user(),database(),version()--")
            else:
                # 6-20列：填充NULL
                cols = ['1', "'SQL_INJECTED'", 'user()', 'database()', 'version()']
                cols.extend(['NULL'] * (col_count - 5))
                payloads.append(f"' UNION SELECT {','.join(cols)}--")
    
    return payloads
```

---

## 修复优先级

### 高优先级（立即修复）
1. ✅ **CVE-2024-7347误报** - 已修复
2. 🔧 **PHP漏洞检测** - 需要调试
3. 🔧 **UNION注入支持20列** - 需要实现

### 中优先级（1-2天）
4. **前端漏洞检测** - 需要添加更多检测

### 低优先级（1周）
5. **自动列数探测** - 需要异步HTTP请求

---

## 立即修复：扩展到20列

让我现在就修复问题4：
