# ✅ Stealth API 问题已修复！

## 🐛 问题描述

之前的错误：
```
AttributeError: 'Stealth' object has no attribute 'apply_stealth'. 
Did you mean: 'apply_stealth_sync'?
```

## 🔧 根本原因

`playwright-stealth` 的正确用法是：
1. ❌ **错误**：在 `page` 对象上应用 Stealth
2. ✅ **正确**：在 `context` 对象上应用 Stealth

## ✅ 修复方案

### 修复前的代码：
```python
self.page = await self.context.new_page()

# 错误：在 page 上应用
stealth = Stealth()
stealth.apply_stealth(self.page)  # ❌ 这个方法不存在
```

### 修复后的代码：
```python
self.page = await self.context.new_page()

# 正确：在 context 上应用
if STEALTH_AVAILABLE and self.use_stealth:
    try:
        stealth = Stealth()
        await stealth.apply_stealth_async(self.context)  # ✅ 正确
        print("[Stealth] Playwright Stealth 已启用")
    except Exception as e:
        print(f"[Stealth] 应用失败: {e}")
```

## 🧪 验证结果

测试显示：
- ❌ 在 page 上应用：`navigator.webdriver = True`（未隐藏）
- ✅ 在 context 上应用：`navigator.webdriver = False`（成功隐藏）

## 🚀 现在可以测试了！

### 后端服务状态
- ✅ 已重启（进程 ID: 34）
- ✅ 运行在：http://localhost:8000
- ✅ Stealth API 已修复

### 测试步骤

1. **刷新浏览器**：http://localhost:8000
2. **输入测试目标**：`http://testphp.vulnweb.com/`
3. **不勾选"使用视觉模式"**
4. **点击"开始扫描"**
5. **观察日志**：应该看到 `[Stealth] Playwright Stealth 已启用`

### 预期日志

```
[INFO] 开始扫描目标: http://testphp.vulnweb.com/
[INFO] 正在启动浏览器...
[Stealth] Playwright Stealth 已启用  ← 应该看到这个！
[INFO] 浏览器启动成功
[INFO] 正在访问: http://testphp.vulnweb.com/
[INFO] 等待页面完全加载...
[INFO] 模拟人类浏览行为...
[INFO] DOM模式: 检测到 XX 个可点击元素
```

### 验证 Stealth 是否生效

✅ **成功的标志**：
- 日志中出现 `[Stealth] Playwright Stealth 已启用`
- 页面加载时间较长（5-12秒）
- 日志显示"模拟人类浏览行为"
- 能够成功爬取链接和元素（页面数 > 0）
- 不会立即结束（扫描时间 > 10秒）

❌ **失败的标志**：
- 没有 `[Stealth]` 日志
- 立即结束（0页面，0秒）
- 日志中出现错误

## 📊 Stealth 功能说明

### 自动隐藏的浏览器特征

通过在 context 上应用 Stealth，以下特征会被自动隐藏：

1. **核心特征**：
   - `navigator.webdriver` → `False`（关键！）
   - `window.chrome` → 真实 Chrome 对象
   - `navigator.plugins` → 真实插件列表

2. **浏览器属性**：
   - `navigator.languages` → `['zh-CN', 'zh', 'en-US', 'en']`
   - `navigator.platform` → `'Win32'`
   - `navigator.vendor` → `'Google Inc.'`
   - `navigator.hardwareConcurrency` → `8`
   - `navigator.deviceMemory` → `8`

3. **API 模拟**：
   - Battery API
   - Connection API
   - Permissions API
   - WebGL Vendor/Renderer

### 人类行为模拟

除了 Stealth 插件，还有人类行为模拟：

**页面访问时**：
- 随机延迟 1-2.5 秒
- 随机鼠标移动 2-4 次
- 随机滚动页面（300-800px）
- 滚动回退（模拟阅读）

**点击元素时**：
- 先移动到附近位置（±50px）
- 短暂停留（0.1-0.3秒）
- 再移动到目标位置
- 停留后点击（0.2-0.5秒）
- 点击后等待（1.5-3秒）

## 🎯 推荐测试顺序

### 1. 简单目标（验证基本功能）
**URL**: `http://testphp.vulnweb.com/`

**预期结果**：
- ✅ 能够爬取多个页面
- ✅ 发现多个漏洞
- ✅ 扫描时间 > 30秒

### 2. 中等目标（测试技术栈识别）
**URL**: `http://www.baidu.com`

**预期结果**：
- ✅ 能够爬取首页
- ✅ 识别技术栈（服务器、语言、框架）
- ✅ 扫描时间 > 10秒

### 3. 强反爬虫目标（测试 Stealth 效果）
**URL**: `https://www.stiei.edu.cn/`

**预期结果**：
- ✅ 能够爬取至少 1 个页面
- ✅ 不会立即结束（0页面）
- ✅ 扫描时间 > 15秒

## 🔧 故障排除

### 问题 1: 仍然看到 AttributeError

**解决方案**：
- 确认后端服务已重启（进程 34）
- 刷新浏览器页面
- 清除浏览器缓存

### 问题 2: 日志中没有 "[Stealth]" 提示

**可能原因**：
- Stealth 插件未正确安装
- 配置中禁用了 Stealth

**解决方案**：
```bash
cd backend
pip install playwright-stealth
# 重启后端服务
```

### 问题 3: 扫描仍然立即结束

**可能原因**：
- 目标网站反爬虫极强
- 网络问题

**解决方案**：
1. 先测试简单目标：`http://testphp.vulnweb.com/`
2. 检查网络连接
3. 查看详细日志

## 📚 技术细节

### playwright-stealth API

正确的 API 用法：

```python
from playwright_stealth.stealth import Stealth

# 创建 Stealth 实例
stealth = Stealth()

# 在 BrowserContext 上应用（异步）
await stealth.apply_stealth_async(context)

# 或在 BrowserContext 上应用（同步）
stealth.apply_stealth_sync(context)
```

### 可用方法

`Stealth` 类提供以下方法：
- `apply_stealth_async(context)` - 异步应用（推荐）
- `apply_stealth_sync(context)` - 同步应用
- 以及 40+ 个单独的脚本方法

## ✅ 验证清单

- [x] Stealth API 已修复
- [x] 后端服务已重启（进程 34）
- [x] 在 context 上应用 Stealth
- [ ] 测试扫描功能
- [ ] 验证日志中出现 "[Stealth]" 提示
- [ ] 验证能够成功爬取页面

---

## 🎉 准备就绪！

API 问题已修复，后端服务正在运行。

**现在请刷新浏览器并开始测试！**

http://localhost:8000
