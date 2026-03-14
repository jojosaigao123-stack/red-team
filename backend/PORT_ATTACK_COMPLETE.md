# 端口一键攻击功能 - 完整实现

## ✅ 已完成的功能

### 支持的协议攻击

| 端口 | 协议 | 状态 | 攻击方式 | 显示信息 |
|------|------|------|----------|----------|
| 23 | Telnet | ✅ 完成 | 弱密码 + 命令执行 | FLAG + 凭据 + 输出 |
| 21 | FTP | ✅ 完成 | 匿名登录 + 弱密码 | 凭据 + 文件列表 |
| 22 | SSH | ✅ 完成 | 弱密码爆破 | 凭据 + 系统信息 |
| 3306 | MySQL | ✅ 完成 | 弱密码爆破 | 凭据 + 数据库列表 + 版本 |
| 5432 | PostgreSQL | ✅ 完成 | 弱密码爆破 | 凭据 + 数据库列表 + 版本 |
| 1433 | MSSQL | ✅ 完成 | 弱密码爆破 | 凭据 + 数据库列表 + 版本 |
| 3389 | RDP | 🚧 预留 | - | - |
| 445 | SMB | 🚧 预留 | - | - |

---

## 📁 新增文件

### 1. `backend/ftp_api.py` - FTP攻击API
```python
功能:
- 匿名登录尝试
- 弱密码爆破 (admin/ftp/root + 常见密码)
- 获取文件列表
- 获取当前目录

端点:
- POST /api/ftp/exploit - 利用FTP弱密码
- POST /api/ftp/brute-force - 暴力破解FTP

返回:
{
  "success": true,
  "credentials": {"username": "admin", "password": "admin"},
  "files": ["file1.txt", "file2.txt"],
  "current_dir": "/home/ftp",
  "message": "FTP登录成功! 发现 10 个文件"
}
```

### 2. `backend/ssh_api.py` - SSH攻击API
```python
功能:
- 弱密码爆破 (root/admin/ubuntu + 常见密码)
- 执行系统命令获取信息 (uname/whoami/id)
- 需要paramiko库

端点:
- POST /api/ssh/exploit - 利用SSH弱密码
- POST /api/ssh/brute-force - 暴力破解SSH

返回:
{
  "success": true,
  "credentials": {"username": "root", "password": "123456"},
  "system_info": {
    "uname": "Linux ubuntu 5.4.0",
    "whoami": "root",
    "id": "uid=0(root) gid=0(root)"
  },
  "message": "SSH登录成功!"
}
```

### 3. `backend/database_api.py` - 数据库攻击API
```python
功能:
- MySQL弱密码爆破 (需要pymysql)
- PostgreSQL弱密码爆破 (需要psycopg2)
- MSSQL弱密码爆破 (需要pymssql)
- 获取数据库列表和版本信息

端点:
- POST /api/database/exploit - 利用数据库弱密码

返回:
{
  "success": true,
  "credentials": {"username": "root", "password": ""},
  "version": "MySQL 5.7.33",
  "databases": ["mysql", "information_schema", "test"],
  "message": "MySQL登录成功! 发现 3 个数据库"
}
```

---

## 🔧 修改的文件

### 1. `backend/main.py`
添加了新API的注册：
```python
# 注册FTP漏洞利用API
from ftp_api import register_ftp_routes
register_ftp_routes(app)

# 注册SSH漏洞利用API
from ssh_api import register_ssh_routes
register_ssh_routes(app)

# 注册数据库漏洞利用API
from database_api import register_database_routes
register_database_routes(app)
```

### 2. `src/web/public/app.js`

#### 修改1: 实现FTP攻击
```javascript
async function attackFTP(host, port) {
  const response = await fetch(`${API_BASE}/api/ftp/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ host, port, timeout: 10 })
  });
  return await response.json();
}
```

#### 修改2: 实现SSH攻击
```javascript
async function attackSSH(host, port) {
  const response = await fetch(`${API_BASE}/api/ssh/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ host, port, timeout: 10 })
  });
  return await response.json();
}
```

#### 修改3: 实现数据库攻击
```javascript
async function attackDatabase(host, port, dbType) {
  const response = await fetch(`${API_BASE}/api/database/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ host, port, db_type: dbType, timeout: 10 })
  });
  return await response.json();
}
```

#### 修改4: 增强结果显示
```javascript
function displayAttackResult(resultDiv, result, serviceName) {
  // 支持显示:
  // - FLAG (Telnet)
  // - 凭据 (所有协议)
  // - 文件列表 (FTP)
  // - 数据库列表 (MySQL/PostgreSQL/MSSQL)
  // - 系统信息 (SSH)
  // - 版本信息 (数据库)
  // - 完整输出 (Telnet)
}
```

---

## 🎯 使用方法

### 1. 安装依赖（可选）
```bash
# FTP攻击 - 内置ftplib，无需安装

# SSH攻击 - 需要paramiko
pip install paramiko

# MySQL攻击 - 需要pymysql
pip install pymysql

# PostgreSQL攻击 - 需要psycopg2
pip install psycopg2-binary

# MSSQL攻击 - 需要pymssql
pip install pymssql
```

**注意**: 如果没有安装对应的库，攻击会返回提示信息，不会报错。

### 2. 启动服务器
```bash
cd backend
python main.py
```

### 3. 扫描目标
```
1. 打开Web界面
2. 切换到"主机扫描"标签
3. 输入目标IP
4. 选择扫描模式
5. 点击"开始扫描"
```

### 4. 一键攻击
```
1. 等待扫描完成
2. 在"开放端口"标签页找到目标端口
3. 点击"🔥 一键攻击"按钮
4. 查看攻击结果
```

---

## 📊 攻击结果示例

### Telnet攻击结果
```
✅ Telnet 攻击成功!
🚩 FLAG: b40abdfe23665f766f9c61ecba8a4c19
🔑 凭据: root / (空)
[查看完整输出]
```

### FTP攻击结果
```
✅ FTP 攻击成功!
🔑 凭据: anonymous / (空) (匿名登录)
📁 文件列表 (5个):
  - welcome.txt
  - readme.md
  - data.zip
  - backup.tar.gz
  - config.ini
FTP登录成功! 发现 5 个文件
```

### SSH攻击结果
```
✅ SSH 攻击成功!
🔑 凭据: root / 123456
💻 系统信息:
  - uname: Linux ubuntu 5.4.0-42-generic x86_64
  - whoami: root
  - id: uid=0(root) gid=0(root) groups=0(root)
```

### MySQL攻击结果
```
✅ MySQL 攻击成功!
🔑 凭据: root / (空)
🗄️ 数据库列表 (3个):
  - mysql
  - information_schema
  - test
版本: 5.7.33-0ubuntu0.18.04.1
MySQL登录成功! 发现 3 个数据库
```

---

## 🔒 安全说明

### 弱密码字典

**FTP**:
- 用户名: anonymous, admin, ftp, root, user
- 密码: (空), admin, 123456, password, ftp, 12345

**SSH**:
- 用户名: root, admin, user, ubuntu, centos
- 密码: root, admin, 123456, password, toor, 12345, ubuntu

**MySQL**:
- 用户名: root, admin, mysql, user
- 密码: (空), root, admin, 123456, password, mysql, 12345

**PostgreSQL**:
- 用户名: postgres, admin, user
- 密码: (空), postgres, admin, 123456, password, 12345

**MSSQL**:
- 用户名: sa, admin, user
- 密码: (空), sa, admin, 123456, password, 12345

### 使用限制
- 仅用于授权的渗透测试
- 不要攻击未经授权的目标
- 遵守当地法律法规
- 建议在隔离环境中测试

---

## 🚀 性能优化

### 超时设置
- 默认超时: 10秒
- 可通过API参数调整
- 建议HTB靶机使用较长超时

### 并发控制
- 当前为串行尝试
- 可优化为并发爆破（需要限流）
- 建议添加延迟避免触发防护

### 字典优化
- 当前使用小型字典（快速）
- 可扩展为大型字典（更全面）
- 支持自定义用户名/密码列表

---

## 🎉 总结

现在所有常见端口都支持一键攻击：

1. ✅ **Telnet (23)**: 弱密码 + 命令执行 + FLAG提取
2. ✅ **FTP (21)**: 匿名登录 + 弱密码 + 文件列表
3. ✅ **SSH (22)**: 弱密码 + 系统信息
4. ✅ **MySQL (3306)**: 弱密码 + 数据库列表
5. ✅ **PostgreSQL (5432)**: 弱密码 + 数据库列表
6. ✅ **MSSQL (1433)**: 弱密码 + 数据库列表

**用户只需点击一个按钮，就能自动完成从扫描到攻击的全流程！**

---

## 📝 下一步扩展

可选的功能增强：

1. **RDP攻击** (端口3389)
   - 需要rdpy或pyrdp库
   - 弱密码爆破
   - 截图功能

2. **SMB攻击** (端口445)
   - 需要impacket库
   - 弱密码爆破
   - 共享枚举
   - EternalBlue检测

3. **Redis攻击** (端口6379)
   - 无密码访问
   - 主从复制RCE
   - 写入webshell

4. **MongoDB攻击** (端口27017)
   - 无密码访问
   - 数据库枚举

5. **自定义字典**
   - 支持上传自定义用户名/密码文件
   - 支持从历史攻击中学习

6. **攻击报告**
   - 保存攻击历史
   - 生成攻击报告
   - 导出凭据列表
