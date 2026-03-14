# 扫描器问题诊断与解决方案

## 问题总结

### 1. 扫描立即结束（0页面，0秒）

**原因**：
- 当 `useVision=False` 时，代码使用 `WebCrawler`（基于 aiohttp）
- `WebCrawler` 在当前网络环境下存在 DNS 解析问题
- 导致无法访问目标网站，扫描立即失败

**解决方案**：
- ✅ 已修改 `VulnerabilityScanner.__init__` 方法
- ✅ 现在**始终使用 `PlaywrightCrawler`**（更可靠的浏览器爬虫）
- ✅ `useVision` 参数只控制是否启用视觉分析，不影响爬虫选择

### 2. 目标网站反爬虫保护

**问题**：
- 目标网站 `https://www.stiei.edu.cn/` 有强反爬虫保护
- 返回混淆的 JavaScript，页面内容只显示 "412"
- 即使等待 20 秒，DOM 中也没有链接或元素

**已实施的改进**：
- ✅ 增加页面等待时间：从 2 秒增加到 5 秒
- ✅ 改变加载策略：从 `networkidle` 改为 `domcontentloaded` + 手动等待
- ✅ 添加反反爬虫配置：
  - 隐藏 webdriver 特征
  - 注入脚本覆盖自动化检测
  - 模拟真实浏览器环境（User-Agent、语言、时区）
- ✅ 改进日志：显示找到的链接数量，警告反爬虫保护

**建议**：
- 🔸 测试其他目标网站（反爬虫较弱的）
- 🔸 如果需要扫描强反爬虫网站，考虑：
  - 使用 Playwright Stealth 插件
  - 添加更多随机延迟
  - 使用代理池
  - 模拟更多人类行为（鼠标移动、滚动）

### 3. 视觉分析被阿里云审核拦截

**问题**：
- 阿里云内容审核拦截页面截图
- 错误信息：`data_inspection_failed` 或 `inappropriate`
- 导致视觉分析无法返回可点击元素

**解决方案**：
- ✅ 添加自动降级逻辑：
  - 视觉分析失败时，自动切换到 DOM 模式
  - DOM 模式直接从页面 DOM 提取可点击元素（button、a、input 等）
  - 记录日志说明降级原因
- ✅ 改进错误处理：
  - 捕获内容审核错误，不中断扫描
  - 显示友好的错误信息
- ✅ 优化 DOM 提取：
  - 支持多种选择器（button、a、nav、.btn 等）
  - 检查元素可见性
  - 去重（避免重复位置）
  - 最多返回 20 个元素

## 当前架构

```
VulnerabilityScanner
├── PlaywrightCrawler (浏览器爬虫)
│   ├── 视觉模式 (useVision=true)
│   │   ├── VisionAnalyzer (通义千问视觉模型)
│   │   └── 降级到 DOM 模式（如果视觉失败）
│   └── DOM 模式 (useVision=false)
│       └── 直接提取 DOM 元素
├── TechStackDetector (技术栈检测)
└── RuleBasedAnalyzer (规则引擎)
    └── VulnRuleEngine (143+ CVE 规则)
```

## 测试建议

### 推荐的测试目标

1. **专业漏洞测试网站**（无反爬虫）：
   - http://testphp.vulnweb.com/
   - http://demo.testfire.net/
   - http://zero.webappsecurity.com/

2. **常见网站**（反爬虫较弱）：
   - http://www.baidu.com
   - http://www.example.com

3. **原目标**（反爬虫强）：
   - https://www.stiei.edu.cn/
   - 建议先测试上面的网站，确认功能正常后再测试

### 测试步骤

1. **测试基本功能**（不使用视觉）：
   ```bash
   cd backend
   python test_scan_simple.py http://testphp.vulnweb.com/
   ```

2. **测试视觉模式**：
   ```bash
   python test_scan_simple.py http://www.baidu.com true
   ```

3. **通过 Web UI 测试**：
   - 打开 http://localhost:8000
   - 输入目标 URL
   - 取消勾选"使用视觉模式"（推荐先测试 DOM 模式）
   - 点击"开始扫描"
   - 观察日志输出

## 预期行为

### DOM 模式（useVision=false）

```
[INFO] 开始扫描目标: http://testphp.vulnweb.com/, 视觉模式: False
[INFO] 正在启动浏览器...
[✓] 浏览器启动成功
[INFO] 正在访问: http://testphp.vulnweb.com/
[INFO] 等待页面完全加载...
[INFO] DOM模式: 检测到 15 个可点击元素
[页面] http://testphp.vulnweb.com/ - 链接: 28, 表单: 2
[技术栈] 服务器: nginx
[技术栈] 语言: PHP
[漏洞] [MEDIUM] header - http://testphp.vulnweb.com/
       缺少 X-FRAME-OPTIONS 响应头，点击劫持防护缺失
[漏洞] [HIGH] xss - http://testphp.vulnweb.com/?search=test
       参数 search 可能存在 XSS 漏洞
...
[进度] 阶段: analyzing, 页面: 10, 漏洞: 25
扫描完成!
```

### 视觉模式（useVision=true）

如果视觉分析成功：
```
[INFO] 正在进行视觉分析...
[INFO] 视觉分析完成，找到 12 个可点击元素
```

如果视觉分析失败（内容审核）：
```
[WARNING] Vision analysis skipped: 页面内容被云端审核拦截，跳过视觉分析
[WARNING] 视觉分析无结果，已降级到DOM模式 (找到 15 个元素)
```

## 代码修改总结

### scanner.py

1. **VulnerabilityScanner.__init__**：
   - 移除了 `if self.use_vision` 判断
   - 始终使用 `PlaywrightCrawler`
   - 只将 `useVision` 传递给爬虫配置

2. **PlaywrightCrawler.start_browser**：
   - 添加反反爬虫参数
   - 注入脚本隐藏 webdriver 特征

3. **PlaywrightCrawler.crawl_page**：
   - 增加等待时间到 5 秒
   - 改用 `domcontentloaded` + 手动等待
   - 添加视觉分析降级逻辑
   - 改进日志输出

4. **PlaywrightCrawler._extract_clickable_elements**：
   - 优化 DOM 元素提取
   - 支持更多选择器
   - 去重和可见性检查

### vuln_rules.py

- 已完整实现 143+ CVE 检测规则
- 支持版本比较
- 支持多种检测方法（pattern、cookie、header、version）

## 下一步建议

1. **立即测试**：
   - 刷新 Web UI 页面
   - 使用推荐的测试目标
   - 先测试 DOM 模式（不勾选视觉）

2. **如果仍然失败**：
   - 检查浏览器日志（F12 开发者工具）
   - 检查后端日志（终端输出）
   - 运行测试脚本获取详细输出

3. **优化方向**：
   - 如果 DOM 模式工作正常，可以继续使用
   - 如果需要视觉模式，考虑更换视觉 API 或添加内容过滤
   - 对于强反爬虫网站，考虑添加 Stealth 插件

## 常见问题

### Q: 为什么不使用视觉模式也能工作？
A: DOM 模式直接从页面 HTML 提取元素，不需要视觉 API，更快更稳定。

### Q: 视觉模式的优势是什么？
A: 视觉模式可以识别图片按钮、Canvas 元素等 DOM 难以识别的内容，但需要 API 支持。

### Q: 如何处理强反爬虫网站？
A: 
1. 使用 Playwright Stealth 插件
2. 添加更多随机延迟
3. 使用代理池
4. 考虑使用专业的反反爬虫服务

### Q: CVE 检测准确吗？
A: CVE 检测基于特征匹配（响应头、Cookie、HTML 特征），可能存在误报。建议人工验证高危漏洞。
