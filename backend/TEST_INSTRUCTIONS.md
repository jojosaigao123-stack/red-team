# ✅ Stealth 功能测试指南

## 当前状态

根据上下文信息：
- ✅ `playwright-stealth 2.0.0` 已安装
- ✅ 后端服务已重启（进程 ID: 31）
- ✅ `scanner.py` 已集成 Stealth 功能
- ✅ 人类行为模拟已实现

## 🚀 立即开始测试

### 步骤 1: 刷新浏览器
打开或刷新：http://localhost:8000

### 步骤 2: 测试简单目标（推荐先测试）

**目标 URL**: `http://testphp.vulnweb.com/`

**配置**:
- ❌ 不勾选 "使用视觉模式"（推荐）
- ✅ 其他保持默认

**点击**: "开始扫描"

**预期日志**:
```
[INFO] 开始扫描目标: http://testphp.vulnweb.com/
[INFO] 正在启动浏览器...
[Stealth] Playwright Stealth 已启用  ← 关键！看到这个说明成功
[INFO] 浏览器启动成功
[INFO] 正在访问: http://testphp.vulnweb.com/
[INFO] 等待页面完全加载...
[INFO] 模拟人类浏览行为...  ← 人类行为模拟
[INFO] DOM模式: 检测到 XX 个可点击元素
...
```

### 步骤 3: 测试原目标（强反爬虫）

如果步骤 2 成功，再测试：`https://www.stiei.edu.cn/`

## 🔍 验证 Stealth 是否生效

### 方法 1: 查看日志
扫描开始后，在日志中查找：
```
[Stealth] Playwright Stealth 已启用
```

### 方法 2: 观察行为
- ✅ 页面加载时间较长（5-12秒）
- ✅ 日志显示"模拟人类浏览行为"
- ✅ 能够成功爬取链接和元素
- ✅ 不会立即结束（0页面，0秒）

### 方法 3: 检查扫描结果
- ✅ 页面数 > 0
- ✅ 链接数 > 0
- ✅ 扫描时间 > 10秒
- ✅ 发现了漏洞或安全问题

## 📊 Stealth 功能说明

### 自动隐藏的浏览器特征（40+）

1. **核心特征**:
   - `navigator.webdriver` → `undefined`
   - `window.chrome` → 真实 Chrome 对象
   - `navigator.plugins` → 真实插件列表

2. **浏览器属性**:
   - `navigator.languages` → `['zh-CN', 'zh', 'en-US', 'en']`
   - `navigator.platform` → `'Win32'`
   - `navigator.vendor` → `'Google Inc.'`
   - `navigator.hardwareConcurrency` → `8`
   - `navigator.deviceMemory` → `8`

3. **API 模拟**:
   - Battery API
   - Connection API
   - Permissions API

### 人类行为模拟

**页面访问时**:
- 随机延迟 1-2.5 秒
- 随机鼠标移动 2-4 次
- 随机滚动页面（300-800px）
- 滚动回退（模拟阅读）

**点击元素时**:
- 先移动到附近位置（±50px）
- 短暂停留（0.1-0.3秒）
- 再移动到目标位置
- 停留后点击（0.2-0.5秒）
- 点击后等待（1.5-3秒）

## ⚙️ 配置选项

扫描器支持以下配置（默认都已启用）：

```python
config = {
    'useStealth': True,        # 启用 Stealth 插件
    'simulateHuman': True,     # 启用人类行为模拟
    'useVision': False,        # 是否使用视觉分析
    'maxDepth': 3,             # 爬取深度
    'maxPages': 100,           # 最大页面数
    'maxActionsPerPage': 5,    # 每页最大点击次数
}
```

## 🔧 故障排除

### 问题 1: 日志中没有 "[Stealth]" 提示

**可能原因**: Stealth 插件未正确加载

**解决方案**:
```bash
cd backend
pip install playwright-stealth
# 重启后端服务
```

### 问题 2: 扫描仍然立即结束

**可能原因**:
1. 目标网站反爬虫极强
2. 网络问题
3. 配置问题

**解决方案**:
1. 先测试简单目标：`http://testphp.vulnweb.com/`
2. 检查网络连接
3. 查看详细日志

### 问题 3: 人类行为模拟太慢

**这是正常的！** 人类行为模拟会增加延迟：
- 每个页面增加约 5-10 秒
- 每次点击增加约 2-4 秒

**如果需要加快速度**:
- 可以在前端配置中关闭人类行为模拟
- 但这可能增加被检测的风险

## 📈 性能影响

| 功能 | 额外耗时 | 推荐 |
|------|---------|------|
| Stealth 插件 | +0.5秒/页面 | ✓ 始终启用 |
| 人类行为模拟 | +5-10秒/页面 | ✓ 强反爬虫时启用 |

## 🎯 测试建议

### 逐步测试

```bash
# 步骤 1: 测试简单目标（验证基本功能）
目标: http://testphp.vulnweb.com/
预期: 能够爬取多个页面，发现漏洞

# 步骤 2: 测试中等目标
目标: http://www.baidu.com
预期: 能够爬取首页，识别技术栈

# 步骤 3: 测试原目标（强反爬虫）
目标: https://www.stiei.edu.cn/
预期: 能够爬取至少 1 个页面，不会立即结束
```

### 根据目标调整

**弱反爬虫网站**:
```python
config = {
    'useStealth': True,
    'simulateHuman': False,  # 可以关闭以加快速度
}
```

**强反爬虫网站**（如 stiei.edu.cn）:
```python
config = {
    'useStealth': True,
    'simulateHuman': True,   # 必须启用
    'maxActionsPerPage': 3,  # 减少点击次数
    'maxDepth': 2,           # 减少爬取深度
}
```

## 📚 相关文档

- `STEALTH_FEATURES.md` - 详细功能说明
- `QUICK_START_STEALTH.md` - 快速开始指南
- `INSTALLATION_COMPLETE.md` - 安装完成指南
- `SCAN_ISSUES_SOLUTION.md` - 问题诊断与解决方案

## ✅ 验证清单

安装完成后，请验证：

- [x] `pip list | grep playwright-stealth` 显示 2.0.0
- [x] 后端服务已重启（进程 31）
- [ ] 日志中显示 `[Stealth] Playwright Stealth 已启用`
- [ ] 能够成功爬取测试网站

前两项已完成，现在请测试扫描功能！

---

## 🎉 开始测试吧！

**推荐测试流程**：

1. **刷新浏览器** → http://localhost:8000
2. **输入目标** → `http://testphp.vulnweb.com/`（先测试简单的）
3. **不勾选视觉模式**
4. **点击开始扫描**
5. **观察日志** → 应该看到 `[Stealth]` 提示

如果测试网站成功，再尝试原目标 `https://www.stiei.edu.cn/`

祝扫描顺利！🚀
