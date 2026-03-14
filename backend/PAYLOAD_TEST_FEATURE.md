# 一键测试Payload功能

## 功能说明

为高危和中危漏洞添加了一键测试功能，用户可以直接在页面上点击按钮测试漏洞并查看结果。

## 功能特点

### ✅ 支持的漏洞类型

1. **SQL注入 (sqli)** - 检测SQL错误信息
2. **XSS (xss)** - 检测payload反射
3. **远程代码执行 (rce)** - 检测命令执行输出
4. **文件包含 (lfi/path_traversal)** - 检测文件内容泄露
5. **XXE注入 (xxe)** - 检测XML实体

### 🎯 测试结果状态

- **✅ 漏洞确认** - 检测到明确的漏洞特征（红色）
- **⚠️ 无法确认** - 可能存在但需要进一步验证（橙色）
- **❌ 未发现漏洞** - 未检测到漏洞特征（绿色）
- **❌ 测试失败** - 请求失败或超时（灰色）

### 📊 显示内容

- **状态码** - HTTP响应状态码
- **证据** - 检测到的漏洞特征（如SQL错误信息）
- **响应片段** - 前500字符的响应内容
- **测试URL** - 完整的测试URL

## 使用方法

### 1. 扫描网站
```
http://testphp.vulnweb.com/
```

### 2. 查看漏洞列表
扫描完成后，在"漏洞"标签页查看检测到的漏洞

### 3. 点击漏洞查看详情
点击任意高危或中危漏洞，打开详情弹窗

### 4. 一键测试
在详情弹窗中，点击 **"🚀 自动测试"** 按钮

### 5. 查看结果
- 测试结果会实时显示在弹窗中
- 包含状态、证据、响应片段等信息

## 技术实现

### 前端 (app.js)

```javascript
// 测试漏洞函数
async function testVulnerability(index) {
  const vuln = vulnerabilities[index];
  
  // 发送测试请求
  const response = await fetch(`${API_BASE}/api/test/vulnerability`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      url: vuln.test_url,
      vuln_type: vuln.vulnType,
      severity: vuln.severity,
      payload: vuln.payload
    })
  });
  
  const result = await response.json();
  
  // 显示结果
  if (result.vulnerable) {
    // 漏洞确认
  } else if (result.uncertain) {
    // 无法确认
  } else {
    // 未发现漏洞
  }
}
```

### 后端 (main.py)

```python
@app.post("/api/test/vulnerability")
async def test_vulnerability(request: dict):
    """测试漏洞"""
    url = request.get('url')
    vuln_type = request.get('vuln_type')
    
    # 发送请求
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            text = await response.text()
            
            # 根据漏洞类型分析响应
            if vuln_type == 'sqli':
                # 检测SQL错误
                if 'SQL syntax' in text:
                    return {"vulnerable": True, "evidence": "..."}
            
            # ... 其他类型
    
    return {"vulnerable": False}
```

### 样式 (style.css)

```css
/* 测试区域 */
.test-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  border-radius: 8px;
}

/* 测试按钮 */
.test-payload-btn {
  background: #fbbf24 !important;
  color: #1f2937 !important;
}

/* 测试结果 */
.test-result {
  background: rgba(255, 255, 255, 0.95);
  padding: 15px;
  border-radius: 6px;
}

/* 状态标签 */
.test-status.vulnerable {
  background: #ef4444;  /* 红色 */
}

.test-status.safe {
  background: #10b981;  /* 绿色 */
}

.test-status.uncertain {
  background: #f59e0b;  /* 橙色 */
}
```

## 检测逻辑

### SQL注入检测
```python
sql_errors = [
    r'SQL syntax.*MySQL',
    r'Warning.*mysql_',
    r'MySQLSyntaxErrorException',
    r'PostgreSQL.*ERROR',
    r'SQLite.*error',
    r'ORA-\d{5}',
    r'Microsoft SQL Server',
    # ... 更多模式
]

for pattern in sql_errors:
    if re.search(pattern, text, re.I):
        vulnerable = True
        evidence = match.group(0)
        break
```

### XSS检测
```python
if '<script>alert(1)</script>' in text:
    vulnerable = True
    evidence = "<script>alert(1)</script>"
elif 'alert(1)' in text:
    uncertain = True  # 可能被编码
```

### RCE检测
```python
rce_patterns = [
    r'uid=\d+\([\w-]+\)',  # Linux uid
    r'root:.*:0:0:',       # /etc/passwd
    r'Windows.*Microsoft', # Windows version
]
```

### 文件包含检测
```python
lfi_patterns = [
    r'root:.*:0:0:',      # /etc/passwd
    r'\[boot loader\]',   # boot.ini
    r'<\?php',            # PHP source
]
```

## 示例场景

### 场景1: SQL注入测试

**漏洞信息:**
- 类型: SQL注入
- 位置: `http://testphp.vulnweb.com/listproducts.php?cat=1`
- Payload: `1' AND '1'='1`

**测试URL:**
```
http://testphp.vulnweb.com/listproducts.php?cat=1' AND '1'='1
```

**测试结果:**
```
✅ 漏洞确认
状态码: 200
证据: "You have an error in your SQL syntax"
响应片段: "Warning: mysql_fetch_array()..."
```

### 场景2: XSS测试

**漏洞信息:**
- 类型: XSS
- 位置: `http://testphp.vulnweb.com/search.php?searchFor=test`
- Payload: `<script>alert(1)</script>`

**测试URL:**
```
http://testphp.vulnweb.com/search.php?searchFor=<script>alert(1)</script>
```

**测试结果:**
```
✅ 漏洞确认
状态码: 200
证据: "<script>alert(1)</script>"
响应片段: "Search results for <script>alert(1)</script>"
```

## 优势

1. **一键测试** - 无需手动复制URL到浏览器
2. **自动分析** - 自动检测响应中的漏洞特征
3. **实时反馈** - 立即显示测试结果
4. **详细信息** - 提供状态码、证据、响应片段
5. **安全隔离** - 通过后端代理发送请求，避免CORS问题

## 注意事项

⚠️ **仅用于授权测试**
- 只对有权限的目标进行测试
- 不要用于非法用途

⚠️ **测试限制**
- 超时时间: 10秒
- 仅支持GET请求
- 不支持需要认证的页面

⚠️ **结果解读**
- "漏洞确认"表示检测到明确特征
- "无法确认"需要人工进一步验证
- "未发现漏洞"不代表100%安全

## 后续改进

### 计划功能

1. **支持POST请求** - 测试表单提交
2. **自定义Payload** - 允许用户修改测试payload
3. **批量测试** - 一键测试所有漏洞
4. **导出报告** - 导出测试结果为PDF/HTML
5. **历史记录** - 保存测试历史
6. **更多检测规则** - 增加更多漏洞特征匹配

### 可能的增强

- 支持Cookie和Header配置
- 支持代理设置
- 支持自定义超时时间
- 支持WebSocket实时推送测试进度
- 支持截图对比（视觉验证）

## 文件修改

### 修改的文件

1. `src/web/public/app.js` - 添加测试函数
2. `src/web/public/style.css` - 添加测试样式
3. `backend/main.py` - 添加测试API端点

### 新增代码量

- 前端: ~100行
- 后端: ~150行
- 样式: ~150行

## 测试建议

### 推荐测试目标

1. **testphp.vulnweb.com** - PHP漏洞测试站
2. **WebGoat** - Java漏洞测试站
3. **DVWA** - 多种漏洞测试站

### 测试步骤

1. 启动扫描器
2. 扫描测试目标
3. 等待扫描完成
4. 点击高危/中危漏洞
5. 点击"自动测试"按钮
6. 查看测试结果

## 总结

这个功能让漏洞验证变得更加简单和直观，用户无需手动测试就能快速确认漏洞是否真实存在。特别适合：

- 🎯 快速验证扫描结果
- 📊 生成漏洞证据
- 🔍 减少误报
- ⚡ 提高工作效率

现在你可以：
1. 刷新浏览器
2. 扫描 http://testphp.vulnweb.com/
3. 点击任意SQL注入或XSS漏洞
4. 点击"🚀 自动测试"按钮
5. 查看实时测试结果！
