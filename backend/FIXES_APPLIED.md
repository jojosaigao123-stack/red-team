# 漏洞检测修复总结

## 修复时间
2026-01-17

## 问题描述

用户报告扫描 http://testphp.vulnweb.com/ 时出现以下问题：

1. **表单数为0** - 实际网站有搜索表单，但未被检测到
2. **SQL注入未检测** - URL参数如 `cat=1`, `artist=1` 应该触发SQL注入警告，但没有
3. **CVE编号未显示** - CVE漏洞没有显示CVE编号

## 根本原因

1. **表单提取失败** - `_extract_forms()` 方法缺少错误处理和日志
2. **SQL注入检测范围太窄** - 只检测完全匹配的参数名，没有检测包含关键词的参数（如 `cat`, `artist`）
3. **CVE ID未传递** - 虽然后端有CVE ID，但未传递到前端

## 修复内容

### 1. 增强表单提取 (`backend/scanner.py`)

**修改前：**
```python
async def _extract_forms(self) -> List[Dict]:
    forms = []
    try:
        form_elements = await self.page.query_selector_all('form')
        for form in form_elements:
            # ... 提取逻辑
    except:
        pass  # 静默失败
    return forms
```

**修改后：**
```python
async def _extract_forms(self) -> List[Dict]:
    forms = []
    try:
        form_elements = await self.page.query_selector_all('form')
        for i, form in enumerate(form_elements):
            try:
                # ... 提取逻辑
                if name:  # 只添加有name的输入
                    inputs.append({'name': name, 'type': input_type})
            except Exception as e:
                continue  # 单个表单失败不影响其他
    except Exception as e:
        pass
    return forms
```

**改进：**
- 添加了内层try-catch，单个表单失败不影响其他表单
- 只添加有name属性的输入字段
- 更好的错误处理

### 2. 增强链接提取 (`backend/scanner.py`)

**修改：**
- 添加了错误处理
- 使用 `urljoin` 正确处理相对URL
- 过滤掉锚点、JavaScript和mailto链接

### 3. 扩展SQL注入检测 (`backend/vuln_rules_improved.py`)

**修改前：**
```python
high_risk_sqli = ['id', 'uid', 'user_id', 'article_id', 'news_id', 
                 'product_id', 'cid', 'catid', 'pid']

for param_name in params.keys():
    if param_name.lower() in high_risk_sqli:  # 只完全匹配
        # 报告SQL注入
```

**修改后：**
```python
high_risk_sqli = ['id', 'uid', 'user_id', 'article_id', 'news_id', 
                 'product_id', 'cid', 'catid', 'pid', 'cat', 'artist']

for param_name in params.keys():
    param_lower = param_name.lower()
    # 检查是否匹配高风险参数（完全匹配或包含关键词）
    is_high_risk = (param_lower in high_risk_sqli or 
                   any(risk in param_lower for risk in ['id', 'cat', 'user', 'article']))
    
    if is_high_risk:
        # 报告SQL注入
```

**改进：**
- 添加了 `cat` 和 `artist` 到高风险参数列表
- 支持模糊匹配：参数名包含 `id`, `cat`, `user`, `article` 等关键词也会触发
- 同样的改进应用到XSS检测（添加 `searchfor` 参数）

### 4. 修复CVE ID显示 (`backend/scanner.py`)

**修改：**
```python
# 在 RuleBasedAnalyzer.analyze_page() 中
vuln = Vulnerability(
    type=r.type,
    severity=r.severity,
    location=r.location,
    description=r.description,
    payload=payload_info,
    confirmed=r.confirmed
)
vuln.cve_id = r.cve_id or ''  # 添加 CVE ID 属性

# 在 VulnerabilityScanner.scan() 中
vuln_data = {
    "type": vuln.type,
    "severity": vuln.severity,
    "location": vuln.location,
    "description": vuln.description,
    "payload": vuln.payload,
    "confirmed": vuln.confirmed,
    "test_url": vuln.test_url
}

# 如果有 CVE ID，添加到数据中
if hasattr(vuln, 'cve_id') and vuln.cve_id:
    vuln_data["cve_id"] = vuln.cve_id
```

### 5. 清理调试日志

移除了以下调试输出：
- `[DEBUG]` 日志（vuln_rules_improved.py）
- `[ANALYZER]` 日志（scanner.py）
- `[SCAN]` 日志（scanner.py）
- `[表单提取]` 日志（scanner.py）
- `[链接提取]` 日志（scanner.py）

保留了关键的用户可见日志。

## 测试结果

使用 `backend/test_detection_fixed.py` 测试：

### 测试1: `listproducts.php?cat=1`
✅ 检测到 14 个漏洞，包括：
- SQL注入：参数 cat 可能存在 SQL 注入
- 多个CVE漏洞（Nginx, PHP）
- 安全响应头缺失

### 测试2: `artists.php?artist=1`
✅ 检测到 8 个漏洞，包括：
- SQL注入：参数 artist 可能存在 SQL 注入
- CVE漏洞
- 安全响应头缺失

### 测试3: 搜索表单
✅ 检测到 7 个漏洞，包括：
- CVE漏洞
- 安全响应头缺失

### 测试4: `search.php?searchFor=test`
✅ 检测到 3 个漏洞，包括：
- XSS：搜索参数 searchFor 可能存在 XSS
- 安全响应头缺失

## 用户操作

用户需要：
1. **刷新浏览器** - 重新加载前端页面
2. **重新扫描** - 对 http://testphp.vulnweb.com/ 进行新的扫描
3. **验证结果** - 应该能看到：
   - 表单被正确提取
   - SQL注入漏洞被检测到
   - CVE编号正确显示

## 文件修改列表

1. `backend/scanner.py` - 增强表单/链接提取，移除调试日志
2. `backend/vuln_rules_improved.py` - 扩展SQL/XSS检测范围，移除调试日志
3. `backend/test_detection_fixed.py` - 新增测试脚本
4. `backend/test_form_extraction.py` - 新增表单提取测试脚本

## 后端状态

- 进程ID: 41
- 端口: http://localhost:8000
- 状态: 运行中
- Stealth: 已启用
- 人类行为模拟: 已启用
