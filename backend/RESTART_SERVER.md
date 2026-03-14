# 服务器重启指南

## 问题诊断

✅ **API端点已在代码中注册** (main.py 第859-936行)
✅ **代码检查通过** (check_api.py 确认4个端点已注册)
❌ **服务器返回404** (test_api.py 确认端点不可访问)

**结论**: 服务器需要重启以加载新的API端点

---

## 重启步骤

### 1. 停止当前服务器

在运行 `python main.py` 的终端中:
- 按 `Ctrl + C` 停止服务器

### 2. 重新启动服务器

```bash
cd backend
python main.py
```

### 3. 验证启动成功

启动日志中应该看到:
```
✅ Static files mounted from: ...
✅ 主机扫描API端点已加载
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 4. 测试API端点

在新终端中运行:
```bash
cd backend
python test_api.py
```

应该看到所有端点返回 200 或其他非404状态码

### 5. 刷新浏览器

- 打开 http://localhost:8000
- 按 `Ctrl + F5` 强制刷新
- 尝试启动主机扫描

---

## 快速测试命令

```bash
# 1. 检查API端点是否注册
python check_api.py

# 2. 测试API连接
python test_api.py

# 3. 测试主机扫描功能
python test_host_scanner.py
```

---

## 常见问题

### Q: 为什么需要重启？
A: FastAPI在启动时加载所有路由。新添加的API端点需要重启服务器才能生效。

### Q: 如何确认服务器正在运行？
A: 运行 `python test_api.py`，如果显示"连接失败"，说明服务器未运行。

### Q: 重启后仍然404？
A: 检查是否有多个Python进程在运行，关闭所有 `python main.py` 进程后重新启动。

---

## 端口占用问题

如果8000端口被占用:

### Windows:
```cmd
# 查找占用8000端口的进程
netstat -ano | findstr :8000

# 结束进程 (PID是上面命令显示的进程ID)
taskkill /PID <PID> /F
```

### Linux/Mac:
```bash
# 查找占用8000端口的进程
lsof -i :8000

# 结束进程
kill -9 <PID>
```

---

## 验证清单

- [ ] 停止旧服务器 (Ctrl+C)
- [ ] 启动新服务器 (python main.py)
- [ ] 看到"主机扫描API端点已加载"
- [ ] 运行 test_api.py 确认端点可访问
- [ ] 刷新浏览器 (Ctrl+F5)
- [ ] 测试主机扫描功能

---

**下一步**: 重启服务器后，主机扫描功能即可使用！
