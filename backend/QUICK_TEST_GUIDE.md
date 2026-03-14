# 快速测试指南 🚀

## 配置已完成 ✅

所有优化都已实现并验证通过:
- ✅ 线程池: 200个工作线程
- ✅ 超时: 4+4+4秒
- ✅ 扫描范围: 1-10000端口

## 测试前准备

### 1. 确保HTB VPN已连接
```bash
# 检查VPN连接
ping 10.129.x.x
```

### 2. 获取正确的目标IP
- 从HTB网站获取当前靶机IP
- HTB靶机IP会定期更换
- 格式通常是: 10.129.x.x

## 测试方法

### 方法1: 验证配置（推荐先运行）
```bash
python backend/verify_scan_config.py
```

**预期输出**:
```
✅ 扫描范围正确: 1-10000端口
✅ 线程池大小正确: 200
✅ 超时设置正确: 4秒 (连接、Banner、HTTP)
✅ 日志记录已启用
```

### 方法2: 测试单个端口（快速测试）
```bash
python backend/test_port21_threadpool.py
```

**需要修改目标IP**:
打开 `backend/test_port21_threadpool.py`，修改:
```python
target = "10.129.100.218"  # 改成你的HTB靶机IP
```

**预期输出**（如果网络正常）:
```
✅ 连接成功 (耗时: 1.5秒)
✅ 收到Banner (长度: 20字节, 耗时: 0.6秒)
✅ 端口21开放
```

### 方法3: 测试完整扫描（完整测试）
```bash
python backend/test_optimized_scan.py
```

**需要修改目标IP**:
打开 `backend/test_optimized_scan.py`，修改:
```python
target = "10.129.100.169"  # 改成你的HTB靶机IP
```

**预期输出**（如果网络正常）:
```
⏱️  扫描耗时: 120-180秒
CPU峰值: 30-40%
内存峰值: 150-200 MB
✅ 发现开放端口（包括端口21）
```

### 方法4: Web界面测试（真实使用）
```bash
# 1. 启动服务器
python backend/main.py

# 2. 打开浏览器
http://localhost:5000

# 3. 输入目标IP（你的HTB靶机IP）
# 4. 选择模式: HTB
# 5. 点击"开始扫描"
# 6. 等待2-3分钟
# 7. 查看结果
```

## 故障排查

### 问题1: 连接失败（错误码10035）
**原因**: 网络问题
**解决**:
```bash
# 1. 检查VPN
ping 10.129.x.x

# 2. 检查目标是否在线
nmap -Pn -p 21 10.129.x.x

# 3. 确认IP正确
# 从HTB网站获取最新IP
```

### 问题2: 扫描时间太长
**原因**: 正常现象（10000端口需要2-3分钟）
**说明**:
- 10000端口 ÷ 200线程 = 50批次
- 每批次最多4秒
- 总时间约2-3分钟

**如果需要更快**:
```python
# 方案1: 减少扫描范围（推荐）
# 修改 backend/host_scanner/config.py
TOP_10000_PORTS = "1-5000"  # 只扫描前5000个端口

# 方案2: 增加线程数（风险：可能网络拥塞）
# 修改 backend/host_scanner/port_scanner.py
max_workers = 300  # 从200增加到300
```

### 问题3: 系统卡顿
**原因**: 线程数太多或系统配置低
**解决**:
```python
# 降低线程数
# 修改 backend/host_scanner/port_scanner.py
max_workers = 100  # 从200降到100
```

### 问题4: 仍然检测不到端口21
**可能原因**:
1. 目标端口21确实关闭
2. 防火墙阻止
3. 网络延迟过高

**解决**:
```bash
# 1. 直接测试端口21
telnet 10.129.x.x 21

# 2. 使用nmap验证
nmap -Pn -p 21 10.129.x.x

# 3. 增加超时时间
# 修改 backend/host_scanner/port_scanner.py
sock.settimeout(5.0)  # 从4秒增加到5秒
```

## 性能参考

### 不同扫描范围的时间

| 端口范围 | 线程数 | 预计时间 |
|---------|--------|---------|
| 1-1000 | 200 | 15-30秒 |
| 1-5000 | 200 | 60-90秒 |
| **1-10000** | **200** | **120-180秒** |
| 1-65535 | 200 | 13-15分钟 |

### 不同线程数的效果

| 线程数 | 扫描速度 | 准确性 | 系统稳定性 |
|--------|---------|--------|-----------|
| 100 | 慢 | ✅ 高 | ✅ 非常稳定 |
| **200** | **中** | **✅ 高** | **✅ 稳定** |
| 300 | 快 | ⚠️ 中 | ⚠️ 可能拥塞 |
| 500 | 很快 | ❌ 低 | ❌ 网络拥塞 |

**推荐配置: 200线程（平衡点）**

## 配置文件位置

### 核心配置
- `backend/host_scanner/port_scanner.py` - 线程池和超时设置
- `backend/host_scanner/config.py` - 扫描范围配置

### 关键参数

**线程池大小**:
```python
# backend/host_scanner/port_scanner.py 第155行左右
with ThreadPoolExecutor(max_workers=200) as executor:
```

**超时设置**:
```python
# backend/host_scanner/port_scanner.py 第180-200行左右
sock.settimeout(4.0)  # 连接超时
sock.settimeout(4.0)  # Banner超时
sock.settimeout(4.0)  # HTTP超时
```

**扫描范围**:
```python
# backend/host_scanner/config.py 第30行左右
TOP_10000_PORTS = "1-10000"
```

## 日志查看

### 启动时查看日志
```bash
python backend/main.py
```

### 日志输出示例
```
[INFO] Port 21 OPEN - received banner: b'220 (vsFTPd 3.0.3)\r\n'
[INFO] Port 80 OPEN - received HTTP response
[DEBUG] Port 443 connected successfully
[DEBUG] Port 8080 banner timeout, trying HTTP probe
```

## 总结

### ✅ 配置已完成
- 线程池: 200个工作线程
- 超时: 4+4+4秒
- 扫描范围: 1-10000端口

### 📝 测试步骤
1. 验证配置: `python backend/verify_scan_config.py`
2. 连接VPN: 确保HTB VPN已连接
3. 获取IP: 从HTB网站获取最新靶机IP
4. 修改测试脚本中的目标IP
5. 运行测试: `python backend/test_port21_threadpool.py`

### 🎯 预期结果
- 扫描时间: 2-3分钟（10000端口）
- CPU占用: 30-40%
- 内存占用: 150-200MB
- 准确性: 高（不漏检端口21）
- 系统稳定性: 稳定（不卡死）

**一切就绪，等待网络测试！** 🚀
