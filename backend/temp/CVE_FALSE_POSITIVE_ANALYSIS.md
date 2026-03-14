# CVE误报分析 - 51cg1.com

## 问题总结

扫描 51cg1.com 检测出 63 个CVE漏洞，但大部分是**误报**。

## 误报详情

### 1. Struts2 S2-066 (CVE-2023-50164) - 35个误报

**检测规则：**
```python
{'pattern': r'struts|\.action|\.do', 'severity': 'critical', 'cve': 'CVE-2023-50164'}
```

**误报原因：**
- ❌ 51cg1.com 是博客网站，不是Struts2应用
- ❌ 博客文章**内容**中提到了"Struts2"（因为写了关于这个漏洞的文章）
- ❌ 检测规则只检查HTML内容，没有检查真实的应用特征
- ❌ Payload只是普通URL，不是真正的exploit

**实际情况：**
```
URL: https://51cg1.com/archives/25222/
内容: 这是一篇关于 Struts2 S2-066 漏洞的文章
应用: WordPress博客（不是Struts2）
```

**正确的检测方法：**
1. 检查响应头：`Server: Apache-Coyote` 或 `X-Powered-By: Struts`
2. 检查URL模式：`/xxx.action` 或 `/xxx.do`（真实的Struts2端点）
3. 检查错误页面：Struts2特有的错误信息
4. **不应该检查HTML文本内容**

---

### 2. 用友 NC RCE (CVE-2023-49070) - 27个误报

**检测规则：**
```python
{'pattern': r'用友|yonyou|nc\d+|u8|ufida', 'severity': 'critical', 'cve': 'CVE-2023-49070'}
```

**误报原因：**
- ❌ 同样的问题：博客文章内容中提到了"用友"
- ❌ 检测规则只要HTML中包含"用友"就报告
- ❌ 没有检查真实的用友NC应用特征

**实际情况：**
```
URL: https://51cg1.com/tag/义煤集团职工高飞韩润/
内容: 文章标签或内容可能包含"用友"关键词
应用: WordPress博客（不是用友NC）
```

**正确的检测方法：**
1. 检查特定路径：`/servlet/~ic/`, `/NCFindWeb/`, `/portal/`
2. 检查响应头：用友NC特有的头信息
3. 检查Cookie：`JSESSIONID` + 特定格式
4. **不应该检查HTML文本内容**

---

### 3. PHP Cookie绕过 (CVE-2024-2756) - 1个

**检测规则：**
```python
{'version_lt': '8.3.0', 'severity': 'high', 'cve': 'CVE-2024-2756'}
```

**可能是真实的：**
- ✅ 基于PHP版本检测
- ✅ 如果网站使用 PHP < 8.3.0，这个CVE是真实存在的
- ⚠️ 但需要验证是否真的可以利用

---

## 根本问题

### 问题1：Pattern匹配太宽松

```python
# 当前逻辑（错误）
if 'pattern' in cve_entry:
    pattern = cve_entry['pattern']
    if re.search(pattern, html_lower, re.I):  # ❌ 检查HTML内容
        detected = True  # 误报！
```

**为什么错误：**
- HTML内容包含文章、评论、标签等用户生成的内容
- 博客文章可能讨论任何技术，包括漏洞
- 不能把"提到Struts2"等同于"使用Struts2"

### 问题2：缺少应用特征验证

```python
# 应该检查的特征
- 响应头（Server, X-Powered-By, Set-Cookie）
- URL模式（/xxx.action, /servlet/~ic/）
- 错误页面（框架特有的错误信息）
- 静态资源（/struts/, /yonyou/）
```

### 问题3：Payload不可用

```python
# 当前payload（错误）
payload=f'检测方式: {detection_method}'  # ❌ 只是说明
test_url=url  # ❌ 普通URL，不是exploit
```

**应该提供：**
- 真实的exploit payload
- 可以直接测试的URL
- 验证方法和预期结果

---

## 解决方案

### 方案1：改进检测逻辑（推荐）

```python
# 1. 只检查响应头和URL模式，不检查HTML内容
if 'pattern' in cve_entry:
    pattern = cve_entry['pattern']
    
    # ✅ 检查响应头
    headers_str = str(headers).lower()
    if re.search(pattern, headers_str, re.I):
        detected = True
    
    # ✅ 检查URL路径（不包括查询参数）
    url_path = urlparse(url).path.lower()
    if re.search(pattern, url_path, re.I):
        detected = True
    
    # ❌ 不检查HTML内容
    # if re.search(pattern, html_lower, re.I):  # 移除这行
```

### 方案2：添加应用特征检查

```python
# Struts2特征
struts2_features = [
    'Server: Apache-Coyote',
    'X-Powered-By: Struts',
    'Set-Cookie: JSESSIONID',
    'URL: /xxx.action',
    'URL: /xxx.do',
]

# 用友NC特征
yonyou_features = [
    'URL: /servlet/~ic/',
    'URL: /NCFindWeb/',
    'URL: /portal/',
    'Title: 用友NC',
]
```

### 方案3：添加Exploit生成

```python
# 为每个CVE生成真实的exploit
if cve_id == 'CVE-2023-50164':  # Struts2 S2-066
    # 生成文件上传exploit
    test_url = f"{base_url}/upload.action"
    payload = generate_s2_066_payload(command='whoami')
    
elif cve_id == 'CVE-2023-49070':  # 用友NC
    # 生成用友NC exploit
    test_url = f"{base_url}/servlet/~ic/bsh.servlet.BshServlet"
    payload = generate_yonyou_payload(command='whoami')
```

### 方案4：添加验证机制

```python
# 在报告CVE之前，尝试验证
if cve_entry.get('verify', True):  # 默认验证
    verified = await verify_cve(url, cve_id, payload)
    if not verified:
        continue  # 验证失败，不报告
```

---

## 建议

### 短期修复（快速）

1. **禁用HTML内容检查**
   - 修改 `_check_cve_accurate()` 方法
   - 只检查响应头和URL路径
   - 不检查HTML内容

2. **添加应用特征要求**
   - Struts2: 必须有 `.action` 或 `.do` 在URL路径中
   - 用友NC: 必须有特定路径 `/servlet/~ic/`
   - 不能只依赖关键词匹配

### 长期改进（彻底）

1. **实现真实的Exploit**
   - 为每个CVE编写exploit代码
   - 生成可测试的payload
   - 提供验证方法

2. **添加智能验证**
   - 发送验证请求
   - 检查响应特征
   - 只报告确认的漏洞

3. **改进误报率**
   - 添加白名单（已知的博客、文档网站）
   - 添加黑名单（已知的误报pattern）
   - 使用机器学习减少误报

---

## 测试建议

### 测试真实的漏洞靶场

1. **Struts2 S2-066**
   ```bash
   # 使用Docker搭建
   docker pull vulfocus/struts2-066
   docker run -d -p 8080:8080 vulfocus/struts2-066
   
   # 扫描
   http://localhost:8080
   ```

2. **用友NC**
   ```bash
   # 需要真实的用友NC环境
   # 或使用Vulhub
   ```

3. **testphp.vulnweb.com**
   ```bash
   # 这个靶场有真实的漏洞
   http://testphp.vulnweb.com
   ```

---

## 总结

**当前状态：**
- ❌ 63个CVE检测，大部分是误报
- ❌ Payload不可用
- ❌ 检测逻辑太宽松

**需要修复：**
1. 改进检测逻辑（不检查HTML内容）
2. 添加应用特征验证
3. 生成真实的exploit payload
4. 添加验证机制

**预期效果：**
- ✅ 误报率降低90%+
- ✅ Payload可以直接使用
- ✅ 只报告真实的漏洞
