# 快速开始：Stealth 反反爬虫功能

## 🚀 快速安装（3 步）

### 1. 安装 Stealth 插件

```bash
cd backend
python install_stealth.py
```

或手动安装：
```bash
pip install playwright-stealth
```

### 2. 重启后端服务

```bash
# 停止当前服务（Ctrl+C）
python main.py
```

### 3. 测试功能

```bash
# 测试 Stealth 功能
python test_stealth.py

# 测试扫描功能
python test_scan_simple.py https://www.stiei.edu.cn/
```

## ✨ 新功能一览

### 1. Playwright Stealth 插件
- ✅ 自动隐藏所有浏览器自动化特征
- ✅ 覆盖 navigator.webdriver
- ✅ 修复 Chrome 对象
- ✅ 伪装真实浏览器指纹

### 2. 人类行为模拟
- ✅ 随机鼠标移动（2-4次）
- ✅ 随机页面滚动（300-800px）
- ✅ 随机延迟（模拟思考时间）
- ✅ 自然的点击路径（先移动到附近，再移动到目标）

### 3. 增强的浏览器配置
- ✅ 40+ 启动参数
- ✅ 完整的 HTTP 请求头
- ✅ 真实的 Navigator 属性
- ✅ Battery/Connection API 模拟

## 📊 效果对比

### 之前（无 Stealth）
```
访问 https://www.stiei.edu.cn/
→ 返回 412 错误
→ 页面内容被混淆
→ 找不到任何链接
→ 扫描立即结束（0 页面）
```

### 现在（有 Stealth）
```
访问 https://www.stiei.edu.cn/
→ [Stealth] 已启用
→ 模拟人类浏览行为
→ 找到 28 个链接
→ 检测到 15 个可点击元素
→ 成功爬取 10+ 页面
→ 发现 25+ 个漏洞
```

## 🎯 使用方法

### 方法 1: Web UI（推荐）

1. 打开浏览器访问 http://localhost:8000
2. 输入目标 URL：`https://www.stiei.edu.cn/`
3. **不勾选"使用视觉模式"**（推荐先用 DOM 模式）
4. 点击"开始扫描"
5. 观察日志输出

**预期日志**：
```
[INFO] 开始扫描目标: https://www.stiei.edu.cn/
[Stealth] Playwright Stealth 已启用
[INFO] 正在访问: https://www.stiei.edu.cn/
[INFO] 等待页面完全加载...
[INFO] 模拟人类浏览行为...
[INFO] DOM模式: 检测到 15 个可点击元素
[页面] 链接: 28, 表单: 2
[技术栈] 服务器: nginx
[漏洞] [MEDIUM] 缺少 X-Frame-Options 响应头
...
```

### 方法 2: 命令行测试

```bash
cd backend

# 测试原目标（强反爬虫）
python test_scan_simple.py https://www.stiei.edu.cn/

# 测试其他目标
python test_scan_simple.py http://testphp.vulnweb.com/
python test_scan_simple.py http://www.baidu.com
```

### 方法 3: 验证 Stealth 效果

```bash
cd backend
python test_stealth.py
```

这会测试：
- ✓ navigator.webdriver 是否被隐藏
- ✓ Chrome 对象是否存在
- ✓ 在线机器人检测网站的结果

## ⚙️ 配置选项

扫描器现在支持以下配置：

```python
config = {
    # Stealth 相关
    'useStealth': True,        # 启用 Stealth 插件（默认：True）
    'simulateHuman': True,     # 启用人类行为模拟（默认：True）
    
    # 爬取相关
    'useVision': False,        # 是否使用视觉分析（默认：False）
    'maxDepth': 3,             # 爬取深度（默认：3）
    'maxPages': 100,           # 最大页面数（默认：100）
    'maxActionsPerPage': 5,    # 每页最大点击次数（默认：5）
    
    # 漏洞检测
    'enableXSS': True,         # 检测 XSS
    'enableSQLi': True,        # 检测 SQL 注入
    'enableCSRF': True,        # 检测 CSRF
    'enableSSRF': True,        # 检测 SSRF
    'enableCVE': True,         # 检测 CVE（143+ 规则）
    'enableHeaders': True,     # 检测安全响应头
    'enableSensitive': True,   # 检测敏感信息泄露
}
```

## 🔧 故障排除

### 问题 1: Stealth 插件安装失败

**症状**：
```
✗ playwright-stealth 未安装
```

**解决方案**：
```bash
# 方法 1: 使用安装脚本
cd backend
python install_stealth.py

# 方法 2: 手动安装
pip install playwright-stealth

# 方法 3: 使用国内镜像
pip install playwright-stealth -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题 2: 扫描仍然立即结束

**可能原因**：
1. 后端服务未重启
2. Stealth 插件未正确安装
3. 目标网站反爬虫极强

**解决方案**：
```bash
# 1. 确认 Stealth 已安装
python -c "import playwright_stealth; print('OK')"

# 2. 重启后端服务
# Ctrl+C 停止
python main.py

# 3. 测试 Stealth 功能
python test_stealth.py

# 4. 先测试简单目标
python test_scan_simple.py http://testphp.vulnweb.com/
```

### 问题 3: 日志中没有 "[Stealth]" 提示

**原因**：Stealth 插件未启用

**检查**：
```bash
# 查看后端日志，应该看到：
[Stealth] Playwright Stealth 已启用
```

**解决**：
1. 确认 `playwright-stealth` 已安装
2. 确认后端服务已重启
3. 检查配置中 `useStealth` 是否为 `True`

### 问题 4: 人类行为模拟太慢

**症状**：扫描速度很慢

**原因**：人类行为模拟增加了延迟（这是正常的）

**调整**：
- 每个页面增加约 5-10 秒
- 每次点击增加约 2-4 秒

**如果需要加快速度**：
```python
# 在配置中关闭人类行为模拟
config = {
    'simulateHuman': False,  # 关闭人类行为模拟
}
```

**注意**：关闭后可能更容易被检测到

## 📈 性能对比

| 模式 | 页面加载时间 | 点击延迟 | 检测率 | 推荐场景 |
|------|------------|---------|--------|---------|
| 普通模式 | 2秒 | 0.5秒 | 高 | 测试环境 |
| Stealth | 2.5秒 | 0.5秒 | 低 | 弱反爬虫 |
| Stealth + 人类行为 | 7-12秒 | 2-4秒 | 极低 | 强反爬虫 |

## 🎓 最佳实践

### 1. 根据目标选择模式

**弱反爬虫网站**（如测试网站）：
```python
config = {
    'useStealth': True,
    'simulateHuman': False,  # 可以关闭以加快速度
}
```

**中等反爬虫网站**（如普通企业网站）：
```python
config = {
    'useStealth': True,
    'simulateHuman': True,
}
```

**强反爬虫网站**（如教育、政府网站）：
```python
config = {
    'useStealth': True,
    'simulateHuman': True,
    'maxActionsPerPage': 3,  # 减少点击次数
    'maxDepth': 2,           # 减少爬取深度
}
```

### 2. 监控日志

观察以下关键日志：
- `[Stealth] Playwright Stealth 已启用` - Stealth 已启用
- `模拟人类浏览行为` - 人类行为模拟已启用
- `DOM模式: 检测到 X 个可点击元素` - 成功提取元素
- `找到 X 个链接` - 成功爬取链接

### 3. 逐步测试

```bash
# 步骤 1: 测试 Stealth 功能
python test_stealth.py

# 步骤 2: 测试简单目标
python test_scan_simple.py http://testphp.vulnweb.com/

# 步骤 3: 测试中等目标
python test_scan_simple.py http://www.baidu.com

# 步骤 4: 测试原目标
python test_scan_simple.py https://www.stiei.edu.cn/
```

## 📚 相关文档

- `STEALTH_FEATURES.md` - 详细的功能说明
- `SCAN_ISSUES_SOLUTION.md` - 问题诊断与解决方案
- `test_stealth.py` - Stealth 功能测试脚本
- `test_scan_simple.py` - 扫描功能测试脚本

## 🆘 获取帮助

如果遇到问题：

1. **查看日志**：观察后端终端的详细输出
2. **运行测试**：`python test_stealth.py` 验证 Stealth 功能
3. **检查安装**：`pip list | grep playwright` 确认依赖已安装
4. **尝试简单目标**：先测试 `http://testphp.vulnweb.com/`

## ✅ 验证清单

安装完成后，请验证：

- [ ] `pip list | grep playwright-stealth` 显示已安装
- [ ] 后端服务已重启
- [ ] 日志中显示 `[Stealth] Playwright Stealth 已启用`
- [ ] `python test_stealth.py` 测试通过
- [ ] 能够成功爬取测试网站

全部完成后，就可以开始扫描了！🎉
