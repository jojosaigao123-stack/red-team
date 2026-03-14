# HTB主机扫描器 - 安装和测试指南

## 📦 安装步骤

### 1. 安装nmap

#### Windows
1. 访问 https://nmap.org/download.html
2. 下载 `nmap-<version>-setup.exe`
3. 运行安装程序
4. 安装完成后，将nmap添加到系统PATH

**验证安装:**
```cmd
nmap --version
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install nmap
```

#### macOS
```bash
brew install nmap
```

### 2. 安装Python依赖

```bash
cd backend
pip install -r requirements.txt
```

---

## 🧪 测试步骤

### 测试1: 命令行测试（最简单）

```bash
cd backend
python test_host_scanner.py 127.0.0.1
```

**预期输出:**
```
开始扫描目标: 127.0.0.1
============================================================
扫描ID: xxxxxxxx
扫描进行中...

进度: 5.0% - host_discovery
进度: 20.0% - port_scan
进度: 35.0% - service_detection
进度: 45.0% - os_detection
进度: 100.0% - complete

============================================================
扫描完成!
============================================================
状态: completed
目标: 127.0.0.1
主机状态: up
扫描时长: 45.23秒

开放端口 (5):
  - 22/tcp (ssh)
  - 80/tcp (http)
  - 443/tcp (https)
  - 3306/tcp (mysql)
  - 8080/tcp (http-proxy)

服务信息 (5):
  - 22: ssh OpenSSH 8.2p1
  - 80: http Apache httpd 2.4.41
  ...

操作系统:
  - 家族: Linux
  - 名称: Ubuntu 20.04
  - 置信度: 95.0%
```

### 测试2: Web界面测试

#### 启动服务器
```bash
cd backend
python main.py
```

#### 访问界面
打开浏览器访问: http://localhost:8000

#### 测试步骤
1. 点击"🖥️ 主机扫描"按钮切换模式
2. 输入目标: `127.0.0.1`
3. 选择扫描模式: `HTB模式`
4. 勾选"服务版本检测"和"操作系统识别"
5. 点击"开始扫描"
6. 观察实时进度更新

**预期结果:**
- ✅ 模式切换成功
- ✅ 扫描启动成功
- ✅ 实时进度更新
- ✅ 端口列表显示
- ✅ 服务列表显示
- ✅ 日志实时更新

### 测试3: HTB靶机测试（需要VPN）

#### 连接HTB VPN
```bash
sudo openvpn your-htb-config.ovpn
```

#### 测试连接
```bash
ping 10.129.95.90
```

#### 运行扫描
```bash
cd backend
python test_host_scanner.py 10.129.95.90
```

或使用Web界面:
1. 访问 http://localhost:8000
2. 切换到"主机扫描"模式
3. 输入目标: `10.129.95.90`
4. 选择"HTB模式"
5. 开始扫描

---

## ⚠️ 常见问题

### 问题1: nmap未找到
```
ERROR: Nmap not found
```

**解决方案:**
1. 确认nmap已安装: `nmap --version`
2. Windows: 将nmap添加到系统PATH
3. Linux/Mac: 使用包管理器安装

### 问题2: 权限错误
```
ERROR: You requested a scan type which requires root privileges
```

**解决方案:**
```bash
# Linux/Mac
sudo python test_host_scanner.py <target>

# Windows
# 以管理员身份运行命令提示符
python test_host_scanner.py <target>
```

### 问题3: 主机显示down
```
WARNING: Host appears to be down
```

**可能原因:**
- 目标主机确实离线
- 防火墙阻止了ping
- HTB VPN未连接

**解决方案:**
- 检查网络连接
- 检查VPN状态
- 扫描会继续进行（可能仍能发现端口）

### 问题4: 扫描超时
```
ERROR: Port scan timeout
```

**解决方案:**
- 使用QUICK模式（更快）
- 增加超时时间（修改配置）
- 检查网络连接

---

## 🎯 快速测试清单

- [ ] nmap已安装并可用
- [ ] Python依赖已安装
- [ ] 命令行测试通过（127.0.0.1）
- [ ] Web界面可访问
- [ ] 模式切换正常
- [ ] 扫描启动成功
- [ ] 实时更新正常
- [ ] 结果显示正确

---

## 📝 测试报告模板

```
测试日期: ____________________
测试人员: ____________________

测试环境:
- 操作系统: ____________________
- Python版本: ____________________
- nmap版本: ____________________

测试结果:
[ ] 命令行测试 - 通过/失败
[ ] Web界面测试 - 通过/失败
[ ] HTB靶机测试 - 通过/失败

发现的问题:
1. ____________________
2. ____________________

备注:
____________________
____________________
```

---

## ✅ 验证完成

如果所有测试都通过，说明Phase 1已100%完成，可以开始使用！

**下一步:**
- 扫描HTB靶机
- 开始Phase 2开发（CVE扫描、Web扫描）
- 或继续完善Phase 1功能

---

**祝测试顺利！** 🚀
