# nmap安装验证指南

## 📋 当前状态

nmap尚未正确安装或未添加到系统PATH。

---

## 🔍 验证步骤

### 步骤1: 检查nmap是否已安装

打开**新的**命令提示符或PowerShell窗口，运行：

```powershell
nmap --version
```

**如果成功**，应该看到：
```
Nmap version 7.95 ( https://nmap.org )
Platform: i686-pc-windows-windows
Compiled with: ...
```

**如果失败**，继续下一步。

---

## 📥 安装nmap

### 方法1: 官方安装包（推荐）

1. **下载nmap**
   - 访问：https://nmap.org/download.html
   - 下载：`nmap-7.95-setup.exe`（最新版本）

2. **安装nmap**
   - 运行下载的安装程序
   - **重要**：安装时选择默认选项
   - 默认路径：`C:\Program Files (x86)\Nmap`

3. **添加到PATH**
   
   **方法A: 安装时自动添加**
   - 安装过程中勾选"Add Nmap to PATH"

   **方法B: 手动添加**
   - 右键"此电脑" → "属性"
   - "高级系统设置" → "环境变量"
   - 在"系统变量"中找到"Path"
   - 点击"编辑" → "新建"
   - 添加：`C:\Program Files (x86)\Nmap`
   - 点击"确定"保存所有窗口

4. **重启命令提示符**
   - **重要**：必须关闭并重新打开命令提示符
   - 旧的窗口不会识别新的PATH

5. **验证安装**
   ```powershell
   nmap --version
   ```

---

## 🧪 测试主机扫描器

### 测试1: 验证nmap

```powershell
# 打开新的命令提示符
cd D:\github-project\red-team\backend
nmap --version
```

### 测试2: 扫描本地主机

```powershell
cd D:\github-project\red-team\backend
python test_host_scanner.py 127.0.0.1
```

**预期输出**:
```
开始扫描目标: 127.0.0.1
============================================================
扫描ID: xxxxxxxx
扫描进行中...

[事件] status_change: {'status': 'running'}
[事件] phase_change: {'phase': 'host_discovery', ...}
[事件] host_discovery: {'target': '127.0.0.1', 'status': 'up'}
[事件] port_found: {'port': 135, 'protocol': 'tcp', ...}
...

============================================================
扫描完成!
============================================================
状态: completed
目标: 127.0.0.1
主机状态: up
扫描时长: XX.XX秒

开放端口 (X):
  - 135/tcp (msrpc)
  - 445/tcp (microsoft-ds)
  ...
```

### 测试3: Web界面测试

```powershell
cd D:\github-project\red-team\backend
python main.py
```

然后：
1. 打开浏览器访问：http://localhost:8000
2. 点击"🖥️ 主机扫描"按钮
3. 输入目标：`127.0.0.1`
4. 选择扫描模式：`QUICK`
5. 点击"开始扫描"
6. 观察实时进度和结果

---

## ⚠️ 常见问题

### 问题1: "nmap不是内部或外部命令"

**原因**: nmap未添加到PATH

**解决方案**:
1. 确认nmap已安装
2. 手动添加到PATH（见上面步骤）
3. **重启命令提示符**（重要！）

### 问题2: "找不到nmap.exe"

**原因**: nmap未安装或安装路径不同

**解决方案**:
1. 检查安装路径：
   ```powershell
   dir "C:\Program Files (x86)\Nmap\nmap.exe"
   dir "C:\Program Files\Nmap\nmap.exe"
   ```
2. 如果找到，添加该路径到PATH
3. 如果未找到，重新安装nmap

### 问题3: "权限不足"

**原因**: 某些扫描需要管理员权限

**解决方案**:
```powershell
# 以管理员身份运行命令提示符
python test_host_scanner.py 127.0.0.1
```

### 问题4: 扫描超时

**原因**: 防火墙阻止或网络问题

**解决方案**:
- 使用QUICK模式（更快）
- 检查防火墙设置
- 尝试扫描其他目标

---

## ✅ 验证清单

完成以下检查：

- [ ] nmap已下载
- [ ] nmap已安装
- [ ] nmap已添加到PATH
- [ ] 已重启命令提示符
- [ ] `nmap --version` 命令成功
- [ ] `python test_host_scanner.py 127.0.0.1` 成功
- [ ] Web界面可以访问
- [ ] Web界面扫描功能正常

---

## 🎯 快速测试命令

```powershell
# 1. 验证nmap
nmap --version

# 2. 测试扫描
cd D:\github-project\red-team\backend
python test_host_scanner.py 127.0.0.1

# 3. 启动Web界面
python main.py
# 访问 http://localhost:8000
```

---

## 📞 需要帮助？

如果遇到问题：

1. **检查nmap安装**
   ```powershell
   where nmap
   ```

2. **查看PATH环境变量**
   ```powershell
   $env:Path -split ';' | Select-String -Pattern 'nmap'
   ```

3. **手动运行nmap**
   ```powershell
   & "C:\Program Files (x86)\Nmap\nmap.exe" --version
   ```

4. **查看错误日志**
   - 检查 `backend/logs/` 目录

---

## 🚀 下一步

安装验证成功后：

1. ✅ 测试本地扫描（127.0.0.1）
2. ✅ 测试Web界面
3. ✅ 准备扫描HTB靶机（需要VPN）
4. ✅ 开始Phase 2开发（CVE扫描等）

---

**完成安装后，告诉我结果，我会继续测试！** 🚀
