# Stealth 反反爬虫功能说明

## 新增功能

### 1. Playwright Stealth 插件 ✨

**功能**：自动隐藏浏览器自动化特征

**特性**：
- 自动覆盖 `navigator.webdriver`
- 隐藏 Chrome DevTools Protocol 痕迹
- 修复 `navigator.permissions`
- 修复 `navigator.plugins` 长度
- 修复 Chrome runtime
- 伪装 User-Agent
- 修复 iframe 内容窗口
- 修复媒体编解码器
- 修复 WebGL 供应商
- 修复浏览器语言

**安装**：
```bash
cd backend
python install_stealth.py
```

或手动安装：
```bash
pip install playwright-stealth
```

### 2. 人类行为模拟 🎭

**功能**：模拟真实用户的浏览行为

**包含的行为**：

#### 页面访问时：
- ✓ 随机延迟 1-2.5 秒（模拟思考时间）
- ✓ 随机鼠标移动 2-4 次
- ✓ 随机滚动页面（300-800px）
- ✓ 滚动回退（100-300px，模拟阅读）

#### 点击元素时：
- ✓ 先移动到附近位置（±50px）
- ✓ 短暂停留（0.1-0.3秒）
- ✓ 再移动到目标位置
- ✓ 停留后点击（0.2-0.5秒）
- ✓ 点击后等待（1.5-3秒）

**配置**：
```python
config = {
    'simulateHuman': True,  # 启用人类行为模拟（默认开启）
}
```

### 3. 增强的浏览器指纹 🔒

**新增的浏览器特征**：

#### 启动参数（40+ 个）：
- `--disable-blink-features=AutomationControlled`
- `--disable-infobars`
- `--disable-dev-tools`
- `--no-first-run`
- `--disable-background-networking`
- `--enable-features=NetworkService`
- 等等...

#### HTTP 请求头：
```
Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8
Accept-Language: zh-CN,zh;q=0.9,en;q=0.8
Accept-Encoding: gzip, deflate, br
Connection: keep-alive
Sec-Fetch-Dest: document
Sec-Fetch-Mode: navigate
Sec-Fetch-Site: none
Sec-Fetch-User: ?1
Cache-Control: max-age=0
```

#### Navigator 属性：
- `navigator.webdriver` → `undefined`
- `navigator.plugins` → 真实的 Chrome 插件列表
- `navigator.languages` → `['zh-CN', 'zh', 'en-US', 'en']`
- `navigator.platform` → `'Win32'`
- `navigator.vendor` → `'Google Inc.'`
- `navigator.maxTouchPoints` → `0`
- `navigator.hardwareConcurrency` → `8`
- `navigator.deviceMemory` → `8`

#### Chrome 对象：
```javascript
window.chrome = {
    runtime: {},
    loadTimes: function() {},
    csi: function() {},
    app: {}
}
```

#### Battery API：
```javascript
navigator.getBattery() → {
    charging: true,
    chargingTime: 0,
    dischargingTime: Infinity,
    level: 1
}
```

#### Connection API：
```javascript
navigator.connection → {
    effectiveType: '4g',
    rtt: 50,
    downlink: 10,
    saveData: false
}
```

### 4. 配置选项

```python
config = {
    'useStealth': True,        # 启用 Stealth 插件（默认开启）
    'simulateHuman': True,     # 启用人类行为模拟（默认开启）
    'useVision': False,        # 是否使用视觉分析
    'maxDepth': 3,             # 爬取深度
    'maxPages': 100,           # 最大页面数
    'maxActionsPerPage': 5,    # 每页最大点击次数
}
```

## 使用方法

### 1. 安装依赖

```bash
cd backend
python install_stealth.py
```

### 2. 重启后端服务

```bash
# 停止当前服务（Ctrl+C）
# 重新启动
python main.py
```

### 3. 测试扫描

**方法 1：Web UI**
1. 打开 http://localhost:8000
2. 输入目标 URL
3. 不勾选"使用视觉模式"（推荐）
4. 点击"开始扫描"

**方法 2：命令行测试**
```bash
cd backend
python test_scan_simple.py https://www.stiei.edu.cn/
```

## 效果对比

### 之前（无 Stealth）

```
[INFO] 正在访问: https://www.stiei.edu.cn/
[WARNING] 未找到任何链接，可能是反爬虫保护
[完成] 0 页面, 0 秒
```

### 现在（有 Stealth + 人类行为）

```
[INFO] 正在访问: https://www.stiei.edu.cn/
[Stealth] Playwright Stealth 已启用
[INFO] 等待页面完全加载...
[INFO] 模拟人类浏览行为...
[INFO] DOM模式: 检测到 15 个可点击元素
[页面] 链接: 28, 表单: 2
[技术栈] 服务器: nginx
[漏洞] [MEDIUM] 缺少安全响应头
...
[完成] 10 页面, 45 秒
```

## 技术原理

### Stealth 插件工作原理

Playwright Stealth 通过以下方式隐藏自动化特征：

1. **覆盖 JavaScript 属性**：在页面加载前注入脚本
2. **修改浏览器指纹**：模拟真实浏览器的各种属性
3. **隐藏 CDP 痕迹**：Chrome DevTools Protocol 的痕迹
4. **修复权限 API**：让权限查询返回正常值

### 人类行为模拟原理

通过随机化以下行为来模拟真实用户：

1. **时间随机化**：所有延迟都是随机的
2. **路径随机化**：鼠标移动路径不是直线
3. **行为多样化**：滚动、移动、停留的组合
4. **自然节奏**：模拟人类的思考和反应时间

## 常见问题

### Q: Stealth 插件安装失败？

A: 尝试手动安装：
```bash
pip install playwright-stealth
```

如果还是失败，检查 Python 版本（需要 3.7+）

### Q: 人类行为模拟会让扫描变慢吗？

A: 是的，但这是必要的。真实用户不会瞬间点击所有链接。
- 每个页面增加约 5-10 秒
- 每次点击增加约 2-4 秒
- 可以通过 `simulateHuman=False` 关闭

### Q: 还是被检测到怎么办？

A: 如果网站的反爬虫非常强，可以尝试：

1. **增加延迟**：修改 `_random_delay` 的参数
2. **减少并发**：降低 `maxActionsPerPage`
3. **使用代理**：配置 `proxy_url`
4. **更换 User-Agent**：修改浏览器配置
5. **添加 Cookie**：手动登录后导出 Cookie

### Q: 如何验证 Stealth 是否生效？

A: 访问这些检测网站：
- https://bot.sannysoft.com/
- https://arh.antoinevastel.com/bots/areyouheadless
- https://pixelscan.net/

正常浏览器应该通过所有检测。

## 性能影响

| 功能 | 额外耗时 | 内存占用 | 推荐 |
|------|---------|---------|------|
| Stealth 插件 | +0.5秒/页面 | +10MB | ✓ 推荐 |
| 人类行为模拟 | +5-10秒/页面 | +5MB | ✓ 推荐 |
| 视觉分析 | +3-5秒/页面 | +50MB | 可选 |

## 最佳实践

1. **始终启用 Stealth**：几乎没有性能损失，但效果显著
2. **根据目标调整人类行为**：
   - 弱反爬虫：可以关闭人类行为模拟
   - 强反爬虫：必须启用人类行为模拟
3. **合理设置延迟**：
   - 测试环境：可以减少延迟
   - 生产环境：建议增加延迟
4. **监控日志**：观察是否被检测到（如返回 403、412 等）

## 更新日志

### v2.0 (当前版本)
- ✓ 添加 Playwright Stealth 插件
- ✓ 添加人类行为模拟
- ✓ 增强浏览器指纹（40+ 启动参数）
- ✓ 优化 HTTP 请求头
- ✓ 添加更多 Navigator 属性覆盖

### v1.0 (之前版本)
- ✓ 基本的 webdriver 隐藏
- ✓ 简单的 User-Agent 设置
- ✓ 基础的等待时间

## 参考资料

- [Playwright Stealth GitHub](https://github.com/AtuboDad/playwright_stealth)
- [Playwright 官方文档](https://playwright.dev/)
- [反爬虫检测原理](https://bot.sannysoft.com/)
- [浏览器指纹技术](https://pixelscan.net/)
