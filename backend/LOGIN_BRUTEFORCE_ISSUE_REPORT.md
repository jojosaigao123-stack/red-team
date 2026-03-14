# 登录爆破功能未执行 - 问题分析报告

## 📋 问题描述

扫描了 `http://10.129.103.202`，检测到登录页面和登录表单，但**没有执行弱密码爆破**。

## 🔍 日志分析

### 扫描日志（scan_id: 46）

```
✅ 高价值页面: http://10.129.103.202
   页面类型: login, 价值分数: 1.00, 优先级: 5
   
检测到技术栈: 服务器: Apache 2.4.38 | 框架: jQuery, Bootstrap

开始分析 1 个页面...
分析页面 (1/1): http://10.129.103.202

❌ 没有看到 "🔐 检测到登录表单，开始弱密码爆破..." 日志
```

### 数据库数据

```
pages表:
  url: http://10.129.103.202
  title: Login
  forms_count: 1  ✅ 检测到1个表单
  
scans表配置:
  enableLoginBruteforce: 未设置 ❌
  bruteforceMaxAttempts: 未设置
  bruteforceDelay: 未设置
```

## 🐛 根本原因

### 原因1: 数据库设计问题

**pages表结构**：
```sql
CREATE TABLE pages (
    id INTEGER PRIMARY KEY,
    scan_id INTEGER,
    url TEXT,
    title TEXT,
    status_code INTEGER,
    links_count INTEGER,
    forms_count INTEGER,  -- ❌ 只存储了表单数量
    created_at TIMESTAMP
)
```

**问题**：
- 只存储了 `forms_count`（表单数量）
- **没有存储表单详细数据**（action, method, inputs等）
- 分析阶段从数据库读取页面数据时，`page.forms` 为空！

### 原因2: 数据流问题

```
爬取阶段:
  ✅ 提取表单 -> forms = [{action, method, inputs}]
  ✅ 存储到内存 -> page.forms = [...]
  ❌ 存储到数据库 -> 只存储 forms_count

分析阶段:
  ❌ 从数据库读取 -> page.forms = None 或 []
  ❌ 检查 if page.forms -> False
  ❌ 跳过登录爆破
```

### 原因3: 配置未传递

扫描配置中没有包含登录爆破相关配置：
```json
{
    "maxDepth": 3,
    "maxPages": 100,
    "concurrency": 5,
    "enableXSS": true,
    "enableSQLi": true,
    "enablePathTraversal": true
    // ❌ 缺少 enableLoginBruteforce
    // ❌ 缺少 bruteforceMaxAttempts
    // ❌ 缺少 bruteforceDelay
}
```

## ✅ 解决方案

### 方案1: 修改数据库结构（推荐）

在 pages 表中添加 forms 字段存储表单详细数据：

```sql
ALTER TABLE pages ADD COLUMN forms TEXT;  -- JSON格式存储表单数据
```

修改存储逻辑：
```python
# 存储页面时
cursor.execute("""
    INSERT INTO pages (scan_id, url, title, forms_count, forms, ...)
    VALUES (?, ?, ?, ?, ?, ...)
""", (scan_id, url, title, len(forms), json.dumps(forms), ...))
```

### 方案2: 在内存中保留表单数据

不从数据库读取，直接在爬取阶段执行爆破：

```python
async def crawl_page(self, url, depth):
    # 爬取页面
    forms = await self._extract_forms()
    
    # 立即执行登录爆破（不等到分析阶段）
    if self.login_bruteforcer and forms:
        for form in forms:
            if self.login_bruteforcer.is_login_form(form):
                await self.login_bruteforcer.smart_brute_force(url, form)
```

### 方案3: 修改前端配置

确保前端发送完整配置：

```javascript
const config = {
    maxDepth: 3,
    maxPages: 100,
    enableXSS: true,
    enableSQLi: true,
    enableLoginBruteforce: true,  // ✅ 添加
    bruteforceMaxAttempts: 30,    // ✅ 添加
    bruteforceDelay: 0.5,          // ✅ 添加
};
```

## 🎯 推荐实施方案

### 短期修复（立即可用）

**方案2 + 方案3**：
1. 在爬取阶段立即执行登录爆破
2. 修改前端添加配置选项

优点：
- 无需修改数据库
- 立即生效
- 不影响现有数据

### 长期优化

**方案1**：
1. 修改数据库结构
2. 存储完整表单数据
3. 支持历史扫描的表单查看

优点：
- 数据完整
- 支持历史回溯
- 更好的可维护性

## 📝 代码修改示例

### 修改1: 在爬取阶段执行爆破

```python
# backend/scanner.py - PlaywrightCrawler.crawl_page()

async def crawl_page(self, url: str, depth: int = 0):
    # ... 爬取页面 ...
    
    forms = await self._extract_forms()
    
    # ✅ 立即执行登录爆破（在爬取阶段）
    if hasattr(self, 'login_bruteforcer') and self.login_bruteforcer and forms:
        for form_idx, form in enumerate(forms):
            if self.login_bruteforcer.is_login_form(form):
                yield ScanEvent(type="log", data={
                    "level": "info",
                    "message": f"🔐 检测到登录表单，开始弱密码爆破..."
                })
                
                try:
                    brute_result = await self.login_bruteforcer.smart_brute_force(
                        url=url,
                        form=form,
                        page_html=html
                    )
                    
                    if brute_result['success']:
                        # 报告成功
                        yield ScanEvent(type="vulnerability_found", data={
                            "type": "weak_password",
                            "severity": "critical",
                            ...
                        })
                except Exception as e:
                    yield ScanEvent(type="log", data={
                        "level": "warning",
                        "message": f"登录爆破失败: {str(e)}"
                    })
    
    # ... 继续爬取 ...
```

### 修改2: 传递爆破器到爬虫

```python
# backend/scanner.py - VulnerabilityScanner.__init__()

# 初始化爬虫时传递爆破器
if PLAYWRIGHT_AVAILABLE:
    self.crawler = PlaywrightCrawler(
        target=target,
        api_key=api_key,
        config=crawler_config
    )
    # ✅ 传递爆破器
    if self.use_login_bruteforce:
        self.crawler.login_bruteforcer = self.login_bruteforcer
```

### 修改3: 前端配置

```javascript
// src/web/public/app.js

function startScan() {
    const config = {
        maxDepth: 3,
        maxPages: 100,
        enableXSS: true,
        enableSQLi: true,
        enablePathTraversal: true,
        // ✅ 添加登录爆破配置
        enableLoginBruteforce: true,
        bruteforceMaxAttempts: 30,
        bruteforceDelay: 0.5,
    };
    
    // 发送扫描请求
    fetch('/api/scan', {
        method: 'POST',
        body: JSON.stringify({ target, config })
    });
}
```

## 🧪 测试验证

修复后需要验证：

1. ✅ 爬取到登录页面
2. ✅ 检测到登录表单
3. ✅ 看到 "🔐 检测到登录表单，开始弱密码爆破..." 日志
4. ✅ 执行爆破尝试
5. ✅ 报告结果（成功或失败）

## 📊 总结

| 问题 | 原因 | 解决方案 | 优先级 |
|------|------|----------|--------|
| 表单数据丢失 | 数据库只存储数量 | 在爬取阶段执行爆破 | 🔴 高 |
| 配置未传递 | 前端未发送配置 | 添加前端配置选项 | 🟡 中 |
| 数据库设计 | 缺少forms字段 | 添加forms字段 | 🟢 低 |

**立即行动**：
1. 修改 scanner.py，在爬取阶段执行登录爆破
2. 修改前端，添加登录爆破配置
3. 重新测试

---

**报告时间**: 2026-01-22
**分析人**: Kiro AI
**状态**: ✅ 问题已定位，解决方案已提供
