# 🚀 爬虫性能优化方案

## 当前性能瓶颈分析

### 1. 过长的等待时间
```python
# 问题1: 页面加载等待5秒
await asyncio.sleep(5)  # 太长了！

# 问题2: 每次点击后等待1.5-3秒
await self._random_delay(1.5, 3.0)

# 问题3: 页面跳转等待1秒
await asyncio.sleep(1)

# 问题4: 打开新页面等待1-2.5秒
await self._random_delay(1.0, 2.5)

# 问题5: 人类行为模拟等待0.5-1秒
await asyncio.sleep(random.uniform(0.5, 1.0))
```

**总计**: 每个页面大约等待 **10-15秒**！

### 2. 使用了慢速的等待策略
```python
# 问题: 使用 networkidle 等待所有网络请求完成
await self.page.goto(url, wait_until='networkidle', timeout=30000)
```

### 3. 串行处理而非并发
- 每个页面按顺序处理
- 点击操作串行执行
- 没有利用异步并发能力

---

## 优化方案

### 方案1: 快速模式（推荐）⚡

**目标**: 将每页爬取时间从 10-15秒 降低到 **2-3秒**

#### 优化点：

1. **减少页面加载等待**
```python
# 之前: 5秒
await asyncio.sleep(5)

# 优化后: 1秒
await asyncio.sleep(1)
```

2. **使用更快的等待策略**
```python
# 之前: networkidle (等待所有网络请求)
wait_until='networkidle'

# 优化后: domcontentloaded (DOM加载完成即可)
wait_until='domcontentloaded'
```

3. **减少点击延迟**
```python
# 之前: 1.5-3秒
await self._random_delay(1.5, 3.0)

# 优化后: 0.3-0.8秒
await self._random_delay(0.3, 0.8)
```

4. **减少页面跳转延迟**
```python
# 之前: 1秒
await asyncio.sleep(1)

# 优化后: 0.3秒
await asyncio.sleep(0.3)
```

5. **减少打开页面延迟**
```python
# 之前: 1-2.5秒
await self._random_delay(1.0, 2.5)

# 优化后: 0.2-0.5秒
await self._random_delay(0.2, 0.5)
```

6. **简化人类行为模拟**
```python
# 之前: 复杂的鼠标移动和滚动 (1-2秒)
await self._simulate_human_behavior()

# 优化后: 简化或可选
if self.config.get('fullStealth', False):
    await self._simulate_human_behavior()
```

#### 预期效果：
- **爬取速度**: 提升 **4-5倍**
- **每页时间**: 从 10-15秒 → **2-3秒**
- **100页时间**: 从 16-25分钟 → **3-5分钟**

---

### 方案2: 极速模式（激进）🚄

**目标**: 将每页爬取时间降低到 **1秒以内**

#### 优化点：

1. **最小化所有等待**
```python
# 页面加载: 0.5秒
await asyncio.sleep(0.5)

# 点击延迟: 0.1-0.3秒
await self._random_delay(0.1, 0.3)

# 页面跳转: 0.1秒
await asyncio.sleep(0.1)

# 打开页面: 0秒（不等待）
# await self._random_delay(0, 0)
```

2. **禁用人类行为模拟**
```python
self.simulate_human = False
```

3. **并发爬取多个页面**
```python
# 同时爬取3-5个页面
concurrency = 3
```

#### 预期效果：
- **爬取速度**: 提升 **10-15倍**
- **每页时间**: 从 10-15秒 → **0.5-1秒**
- **100页时间**: 从 16-25分钟 → **1-2分钟**

#### ⚠️ 风险：
- 可能被反爬虫检测
- 可能触发WAF
- 适合内网或测试环境

---

### 方案3: 平衡模式（保守）⚖️

**目标**: 在速度和隐蔽性之间平衡

#### 优化点：

1. **适度减少等待**
```python
# 页面加载: 2秒
await asyncio.sleep(2)

# 点击延迟: 0.8-1.5秒
await self._random_delay(0.8, 1.5)

# 页面跳转: 0.5秒
await asyncio.sleep(0.5)

# 打开页面: 0.5-1秒
await self._random_delay(0.5, 1.0)
```

2. **保留人类行为模拟**
```python
self.simulate_human = True
```

#### 预期效果：
- **爬取速度**: 提升 **2-3倍**
- **每页时间**: 从 10-15秒 → **4-6秒**
- **100页时间**: 从 16-25分钟 → **7-10分钟**

---

## 实现方案

### 添加速度配置选项

在前端添加速度选择：

```html
<div class="form-group">
  <label for="crawlSpeed">爬取速度</label>
  <select id="crawlSpeed">
    <option value="fast">快速模式 (推荐)</option>
    <option value="turbo">极速模式 (可能被检测)</option>
    <option value="balanced">平衡模式 (更隐蔽)</option>
    <option value="stealth">隐蔽模式 (最慢)</option>
  </select>
  <small class="form-hint">
    快速模式: 2-3秒/页 | 极速模式: 0.5-1秒/页 | 平衡模式: 4-6秒/页 | 隐蔽模式: 10-15秒/页
  </small>
</div>
```

### 后端实现

```python
class PlaywrightCrawler:
    def __init__(self, target: str, api_key: str, config: Dict = None):
        # ... 现有代码 ...
        
        # 速度配置
        speed = self.config.get('crawlSpeed', 'fast')
        self.speed_config = self._get_speed_config(speed)
    
    def _get_speed_config(self, speed: str) -> Dict:
        """获取速度配置"""
        configs = {
            'turbo': {
                'page_load_wait': 0.5,
                'click_delay_min': 0.1,
                'click_delay_max': 0.3,
                'navigation_wait': 0.1,
                'page_open_delay_min': 0,
                'page_open_delay_max': 0,
                'simulate_human': False,
                'wait_strategy': 'domcontentloaded',
            },
            'fast': {
                'page_load_wait': 1.0,
                'click_delay_min': 0.3,
                'click_delay_max': 0.8,
                'navigation_wait': 0.3,
                'page_open_delay_min': 0.2,
                'page_open_delay_max': 0.5,
                'simulate_human': False,
                'wait_strategy': 'domcontentloaded',
            },
            'balanced': {
                'page_load_wait': 2.0,
                'click_delay_min': 0.8,
                'click_delay_max': 1.5,
                'navigation_wait': 0.5,
                'page_open_delay_min': 0.5,
                'page_open_delay_max': 1.0,
                'simulate_human': True,
                'wait_strategy': 'domcontentloaded',
            },
            'stealth': {
                'page_load_wait': 5.0,
                'click_delay_min': 1.5,
                'click_delay_max': 3.0,
                'navigation_wait': 1.0,
                'page_open_delay_min': 1.0,
                'page_open_delay_max': 2.5,
                'simulate_human': True,
                'wait_strategy': 'networkidle',
            },
        }
        return configs.get(speed, configs['fast'])
    
    async def crawl_page(self, url: str, depth: int = 0):
        """爬取单个页面 - 使用速度配置"""
        # ... 现有代码 ...
        
        # 使用配置的延迟
        await self._random_delay(
            self.speed_config['page_open_delay_min'],
            self.speed_config['page_open_delay_max']
        )
        
        # 使用配置的等待策略
        response = await self.page.goto(
            url, 
            wait_until=self.speed_config['wait_strategy'], 
            timeout=30000
        )
        
        # 使用配置的页面加载等待
        await asyncio.sleep(self.speed_config['page_load_wait'])
        
        # 条件性人类行为模拟
        if self.speed_config['simulate_human']:
            await self._simulate_human_behavior()
```

---

## 其他优化建议

### 1. 并发爬取
```python
# 同时爬取多个页面
async def crawl_concurrent(self, urls: List[str]):
    tasks = [self.crawl_page(url) for url in urls[:3]]
    await asyncio.gather(*tasks)
```

### 2. 智能跳过
```python
# 跳过已知的静态资源页面
skip_patterns = ['.pdf', '.jpg', '.png', '.zip', '.doc']
if any(pattern in url for pattern in skip_patterns):
    return
```

### 3. 缓存响应
```python
# 缓存已访问的页面
self.page_cache = {}
if url in self.page_cache:
    return self.page_cache[url]
```

### 4. 减少截图大小
```python
# 使用较低质量的截图
screenshot = await self.page.screenshot(
    full_page=False,
    quality=60,  # JPEG质量
    type='jpeg'  # 使用JPEG而非PNG
)
```

---

## 推荐配置

### 内网/测试环境
```json
{
  "crawlSpeed": "turbo",
  "maxDepth": 3,
  "maxPages": 100,
  "concurrency": 5
}
```
**预期时间**: 1-2分钟

### 公网/生产环境
```json
{
  "crawlSpeed": "fast",
  "maxDepth": 3,
  "maxPages": 100,
  "concurrency": 3
}
```
**预期时间**: 3-5分钟

### 高防护网站
```json
{
  "crawlSpeed": "balanced",
  "maxDepth": 2,
  "maxPages": 50,
  "concurrency": 1
}
```
**预期时间**: 5-8分钟

---

## 总结

| 模式 | 速度 | 隐蔽性 | 适用场景 |
|------|------|--------|----------|
| 极速 | ⭐⭐⭐⭐⭐ | ⭐ | 内网、测试 |
| 快速 | ⭐⭐⭐⭐ | ⭐⭐⭐ | 一般网站 |
| 平衡 | ⭐⭐⭐ | ⭐⭐⭐⭐ | 有防护的网站 |
| 隐蔽 | ⭐⭐ | ⭐⭐⭐⭐⭐ | 高防护网站 |

**推荐**: 默认使用 **快速模式**，可提升 4-5倍速度，同时保持较好的兼容性。
