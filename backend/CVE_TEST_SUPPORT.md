# CVE漏洞测试支持

## ✅ 现在支持CVE测试了！

我已经为CVE类型的漏洞添加了自动测试功能。

## 🎯 支持的CVE类型

### 1. **Spring Boot Actuator暴露**
- **检测路径**: `/actuator/env`, `/actuator/heapdump`, `/actuator/beans`
- **检测方法**: 检查响应中是否包含`env`, `properties`, `beans`等关键词
- **示例CVE**: CVE-2021-21234, CVE-2022-22965

### 2. **Druid监控面板**
- **检测路径**: `/druid/index.html`, `/druid/`
- **检测方法**: 检查响应中是否包含`druid`, `datasource`等关键词
- **示例CVE**: Druid未授权访问

### 3. **Git仓库泄露**
- **检测路径**: `/.git/config`, `/.git/HEAD`
- **检测方法**: 检查响应状态码和内容
- **示例CVE**: Git源代码泄露

### 4. **.env文件泄露**
- **检测路径**: `/.env`
- **检测方法**: 检查是否包含`DB_PASSWORD`, `API_KEY`, `SECRET`等敏感配置
- **示例CVE**: 环境变量泄露

### 5. **PHP Info暴露**
- **检测路径**: `/phpinfo.php`, `/info.php`
- **检测方法**: 检查响应中是否包含`phpinfo()`输出
- **示例CVE**: PHP配置信息泄露

### 6. **Struts2漏洞**
- **检测方法**: 检查响应中是否包含Struts2特征
- **示例CVE**: CVE-2017-5638 (S2-045), CVE-2018-11776 (S2-057)

## 📊 测试结果

### ✅ 漏洞确认
当检测到以下情况时，会标记为"漏洞确认"：
- Spring Actuator返回敏感信息
- Druid面板可访问
- Git仓库文件可读取
- .env文件包含敏感配置
- PHP Info页面暴露
- Struts2框架特征明显

### ⚠️ 无法确认
当检测到以下情况时，会标记为"无法确认"：
- 路径可访问但内容不确定
- 检测到版本信息但需要手动验证
- 响应异常但无明确证据

### ❌ 未发现漏洞
- 路径不存在（404）
- 无法访问（403）
- 无敏感信息泄露

## 🚀 使用示例

### 示例1: Spring Boot Actuator

**扫描结果:**
```
类型: CVE
CVE ID: CVE-2021-21234
描述: Spring Boot Actuator 环境变量暴露
位置: http://example.com/actuator/env
```

**点击测试:**
```
✅ 漏洞确认
状态码: 200
证据: Spring Actuator端点暴露
响应片段: {"activeProfiles":[],"propertySources":[...]}
```

### 示例2: Git仓库泄露

**扫描结果:**
```
类型: CVE
描述: Git 仓库泄露
位置: http://example.com/.git/config
```

**点击测试:**
```
✅ 漏洞确认
状态码: 200
证据: Git仓库文件
响应片段: [core]
	repositoryformatversion = 0
	filemode = true
```

### 示例3: .env文件泄露

**扫描结果:**
```
类型: CVE
描述: 环境配置文件暴露
位置: http://example.com/.env
```

**点击测试:**
```
✅ 漏洞确认
状态码: 200
证据: 环境变量: DB_PASSWORD
响应片段: DB_HOST=localhost
DB_PASSWORD=secret123
API_KEY=sk-xxxxx
```

## 🔍 检测逻辑

### Spring Actuator检测
```python
if 'actuator' in url.lower():
    if status_code == 200 and ('env' in text or 'properties' in text):
        vulnerable = True
        evidence = "Spring Actuator端点暴露"
```

### Git仓库检测
```python
if '.git' in url:
    if status_code == 200 or status_code == 403:
        if 'index' in text or 'HEAD' in text or 'config' in text:
            vulnerable = True
            evidence = "Git仓库文件"
```

### .env文件检测
```python
if '.env' in url:
    if status_code == 200:
        env_patterns = ['DB_PASSWORD', 'API_KEY', 'SECRET', 'AWS_', 'MYSQL_']
        for pattern in env_patterns:
            if re.search(pattern, text, re.I):
                vulnerable = True
                evidence = f"环境变量: {pattern}"
```

### Druid检测
```python
if 'druid' in url.lower():
    if status_code == 200 and ('druid' in text.lower() or 'datasource' in text.lower()):
        vulnerable = True
        evidence = "Druid监控面板"
```

## ⚠️ 限制说明

### 不支持的CVE类型

以下CVE类型**暂不支持**自动测试：

1. **需要复杂exploit的CVE**
   - 例如：反序列化漏洞、内存破坏漏洞
   - 原因：需要特定的exploit代码

2. **需要认证的CVE**
   - 例如：需要登录后才能触发的漏洞
   - 原因：无法自动获取认证凭证

3. **可能造成破坏的CVE**
   - 例如：RCE、文件上传漏洞
   - 原因：测试可能影响目标系统

4. **需要特定环境的CVE**
   - 例如：特定操作系统、特定配置
   - 原因：无法确定目标环境

### 建议

对于不支持自动测试的CVE：
- 查看CVE详情和描述
- 参考公开的exploit代码
- 使用专业工具（如Metasploit）
- 手动验证漏洞

## 📝 测试建议

### 推荐测试目标

1. **Spring Boot应用**
   - 检查 `/actuator/*` 端点
   - 常见于Java Web应用

2. **PHP应用**
   - 检查 `/phpinfo.php`, `/.env`
   - 常见于WordPress、Laravel等

3. **Git部署的应用**
   - 检查 `/.git/` 目录
   - 常见于直接从Git部署的应用

4. **Druid数据库连接池**
   - 检查 `/druid/` 路径
   - 常见于Java应用

### 测试流程

1. **扫描网站** - 等待CVE检测完成
2. **查看CVE漏洞** - 在漏洞列表中找到CVE类型
3. **点击测试** - 点击"🚀 自动测试"按钮
4. **查看结果** - 确认漏洞是否真实存在
5. **手动验证** - 对于"无法确认"的结果，建议手动验证

## 🎯 总结

现在CVE漏洞也支持一键测试了！

**支持的CVE:**
- ✅ Spring Boot Actuator
- ✅ Druid监控面板
- ✅ Git仓库泄露
- ✅ .env文件泄露
- ✅ PHP Info暴露
- ✅ Struts2特征检测

**测试方式:**
1. 刷新浏览器
2. 扫描目标网站
3. 点击CVE漏洞
4. 点击"自动测试"
5. 查看测试结果

**注意事项:**
- 某些CVE需要特定exploit，无法自动测试
- 测试结果仅供参考，建议手动验证
- 只对有权限的目标进行测试
