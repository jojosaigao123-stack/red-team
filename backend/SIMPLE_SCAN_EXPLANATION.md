# 端口扫描 - 简单直接

## 当前实现

**扫描你指定的端口，报告nmap说开放的端口，不过滤，不智能，直接返回结果。**

### 工作流程

```
1. 用户指定端口（如 "1-1000" 或 "21,22,23,80,443"）
2. 调用nmap扫描这些端口
3. 返回nmap报告的所有开放端口
4. 不做任何过滤或判断
```

### 代码逻辑

```python
# 1. 构建nmap命令
cmd = [nmap, '-sS', '-p', ports, '-Pn', '--open', target]

# 2. 执行扫描
result = await run_nmap(cmd)

# 3. 解析XML，返回所有开放端口
return parse_xml(result)
```

**就这么简单，没有任何额外逻辑。**

## 如果nmap失败

会fallback到Python TCP扫描：

```python
# 对每个端口
for port in ports:
    try:
        # 尝试TCP连接
        await asyncio.open_connection(target, port)
        # 连接成功 = 端口开放
        return True
    except:
        # 连接失败 = 端口关闭
        return False
```

## 使用

```bash
# 以管理员权限运行（nmap需要）
右键 backend/restart_as_admin.bat -> 以管理员身份运行

# 然后在Web界面扫描
# 会扫描你指定的所有端口，返回nmap的结果
```

## 总结

- 扫描你指定的端口
- 返回nmap说开放的端口
- 不过滤
- 不智能
- 直接返回结果

**就这么简单。**
