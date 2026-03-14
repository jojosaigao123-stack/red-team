# 📋 历史记录功能使用指南

## 功能说明

扫描历史记录功能已经完全实现，可以保存和查看所有扫描记录，即使刷新页面也不会丢失。

## 使用方法

### 1. 查看历史记录

点击右上角的 **📋 历史记录** 按钮，会弹出历史记录窗口，显示：
- 扫描目标
- 扫描时间
- 扫描状态（运行中、已完成、已停止）
- 扫描页面数
- 发现漏洞数

### 2. 查看历史扫描详情

在历史记录列表中，点击 **查看** 按钮，会：
- 关闭历史记录窗口
- 加载该次扫描的所有数据
- 显示所有页面和漏洞
- 可以查看漏洞详情和进行测试

### 3. 继续未完成的扫描

如果扫描被中途停止（状态为"已停止"），可以：
- 点击 **继续** 按钮
- 扫描会从停止的地方继续
- 已扫描的页面不会重复扫描

### 4. 删除历史记录

点击 **删除** 按钮可以删除不需要的扫描记录。

## 数据持久化

所有扫描数据都保存在 SQLite 数据库中（`backend/scanner.db`），包括：
- 扫描配置
- 爬取的页面
- 发现的漏洞
- 扫描日志

**即使关闭浏览器或重启服务，数据也不会丢失。**

## 自动保存

扫描过程中，数据会实时保存到数据库：
- 每爬取一个页面，立即保存
- 每发现一个漏洞，立即保存
- 扫描状态实时更新

## 恢复扫描结果

如果刷新页面后看不到扫描结果：

1. **点击右上角的 📋 按钮**
2. **在历史记录中找到最近的扫描**
3. **点击"查看"按钮**
4. **所有数据会重新加载到界面**

## 数据库位置

```
backend/scanner.db
```

包含以下表：
- `scans` - 扫描记录
- `pages` - 爬取的页面
- `vulnerabilities` - 发现的漏洞
- `logs` - 扫描日志
- `settings` - 系统设置

## 清理数据

如果需要清理旧数据：

```bash
# 删除数据库文件
rm backend/scanner.db

# 重启服务，会自动创建新数据库
python backend/start_server.py
```

## 常见问题

### Q: 刷新页面后漏洞消失了？
**A**: 点击右上角的 📋 历史记录按钮，找到最近的扫描，点击"查看"即可恢复。

### Q: 可以导出扫描报告吗？
**A**: 当前版本暂不支持导出，但所有数据都在数据库中，可以通过 SQL 查询获取。

### Q: 历史记录会占用多少空间？
**A**: 每次扫描大约占用 1-10 MB，取决于页面数量和漏洞数量。

### Q: 可以删除所有历史记录吗？
**A**: 可以逐个删除，或者直接删除 `scanner.db` 文件。

## 技术细节

### 数据库架构

```sql
-- 扫描记录表
CREATE TABLE scans (
    id INTEGER PRIMARY KEY,
    target TEXT,
    status TEXT,  -- pending, running, completed, stopped, failed
    config TEXT,  -- JSON
    created_at TIMESTAMP,
    completed_at TIMESTAMP,
    pages_scanned INTEGER,
    vulnerabilities_found INTEGER,
    report TEXT  -- JSON
);

-- 页面表
CREATE TABLE pages (
    id INTEGER PRIMARY KEY,
    scan_id INTEGER,
    url TEXT,
    title TEXT,
    status_code INTEGER,
    links_count INTEGER,
    forms_count INTEGER,
    crawled_at TIMESTAMP
);

-- 漏洞表
CREATE TABLE vulnerabilities (
    id INTEGER PRIMARY KEY,
    scan_id INTEGER,
    type TEXT,
    severity TEXT,
    location TEXT,
    description TEXT,
    payload TEXT,
    confirmed BOOLEAN,
    found_at TIMESTAMP
);
```

### API 端点

- `GET /api/scans` - 获取最近的扫描记录
- `GET /api/scan/{scan_id}` - 获取扫描详情
- `GET /api/scan/{scan_id}/vulnerabilities` - 获取漏洞列表
- `GET /api/scan/{scan_id}/pages` - 获取页面列表
- `GET /api/scan/{scan_id}/logs` - 获取扫描日志
- `DELETE /api/scan/{scan_id}` - 删除扫描记录
- `POST /api/scan/{scan_id}/resume` - 继续扫描

## 总结

✅ 历史记录功能已完全实现
✅ 数据持久化到数据库
✅ 支持查看、继续、删除
✅ 刷新页面不会丢失数据

**只需点击右上角的 📋 按钮即可查看所有历史记录！**
