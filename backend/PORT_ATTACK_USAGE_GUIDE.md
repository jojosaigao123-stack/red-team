# 端口一键攻击 - 使用指南

## 🎯 快速开始

### 1. 启动服务器
```bash
cd backend
python main.py
```

你应该看到：
```
✅ [STARTUP] 注册Telnet漏洞利用API...
✅ [STARTUP] Telnet漏洞利用API注册成功
✅ [STARTUP] 注册FTP漏洞利用API...
✅ [STARTUP] FTP漏洞利用API注册成功
✅ [STARTUP] 注册SSH漏洞利用API...
✅ [STARTUP] SSH漏洞利用API注册成功
✅ [STARTUP] 注册数据库漏洞利用API...
✅ [STARTUP] 数据库漏洞利用API注册成功
```

### 2. 打开Web界面
```
浏览器访问: http://localhost:8000
```

### 3. 扫描目标
```
1. 切换到"主机扫描"标签
2. 输入目标IP (例如: 10.129.98.105)
3. 选择扫描模式 (HTB模式/快速扫描/全端口扫描)
4. 点击"开始扫描"
```

### 4. 一键攻击
```
1. 等待扫描完成
2. 切换到"开放端口"标签
3. 找到可攻击的端口（有"🔥 一键攻击"按钮）
4. 点击按钮
5. 查看攻击结果
```

---

## 📋 支持的端口和攻击方式

### ✅ Telnet (端口23)
**攻击方式**: 弱密码爆破 + 命令执行

**尝试的凭据**:
- root / (空)
- root / root
- admin / admin
- admin / 123456

**执行的命令**:
- `cat flag.txt` - 获取flag
- `whoami` - 当前用户
- `id` - 用户权限
- `uname -a` - 系统信息

**返回信息**:
- ✅ 成功: FLAG + 凭据 + 完整输出
- ❌ 失败: 错误信息

**示例结果**:
```
✅ Telnet 攻击成功!
🚩 FLAG: b40abdfe23665f766f9c61ecba8a4c19
🔑 凭据: root / (空)
[查看完整输出] ← 点击展开
```

---

### ✅ FTP (端口21)
**攻击方式**: 匿名登录 + 弱密码爆破

**尝试的凭据**:
1. anonymous / (空) - 匿名登录
2. admin / admin
3. ftp / ftp
4. root / (空)
5. user / password

**返回信息**:
- ✅ 成功: 凭据 + 文件列表 + 当前目录
- ❌ 失败: 错误信息

**示例结果**:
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

**依赖**: 内置ftplib，无需安装

---

### ✅ SSH (端口22)
**攻击方式**: 弱密码爆破 + 系统信息收集

**尝试的凭据**:
- root / root
- root / 123456
- admin / admin
- ubuntu / ubuntu
- centos / centos

**执行的命令**:
- `uname -a` - 系统信息
- `whoami` - 当前用户
- `id` - 用户权限

**返回信息**:
- ✅ 成功: 凭据 + 系统信息
- ❌ 失败: 错误信息

**示例结果**:
```
✅ SSH 攻击成功!
🔑 凭据: root / 123456
💻 系统信息:
  - uname: Linux ubuntu 5.4.0-42-generic x86_64
  - whoami: root
  - id: uid=0(root) gid=0(root) groups=0(root)
```

**依赖**: 需要安装paramiko
```bash
pip install paramiko
```

如果未安装，会显示：
```
❌ 攻击失败: SSH攻击需要安装paramiko库: pip install paramiko
```

---

### ✅ MySQL (端口3306)
**攻击方式**: 弱密码爆破 + 数据库枚举

**尝试的凭据**:
- root / (空)
- root / root
- admin / admin
- mysql / mysql
- user / password

**返回信息**:
- ✅ 成功: 凭据 + 数据库列表 + 版本信息
- ❌ 失败: 错误信息

**示例结果**:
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

**依赖**: 需要安装pymysql
```bash
pip install pymysql
```

---

### ✅ PostgreSQL (端口5432)
**攻击方式**: 弱密码爆破 + 数据库枚举

**尝试的凭据**:
- postgres / (空)
- postgres / postgres
- admin / admin
- user / password

**返回信息**:
- ✅ 成功: 凭据 + 数据库列表 + 版本信息
- ❌ 失败: 错误信息

**示例结果**:
```
✅ PostgreSQL 攻击成功!
🔑 凭据: postgres / postgres
🗄️ 数据库列表 (2个):
  - postgres
  - template1
版本: PostgreSQL 12.5 on x86_64-pc-linux-gnu
PostgreSQL登录成功! 发现 2 个数据库
```

**依赖**: 需要安装psycopg2
```bash
pip install psycopg2-binary
```

---

### ✅ MSSQL (端口1433)
**攻击方式**: 弱密码爆破 + 数据库枚举

**尝试的凭据**:
- sa / (空)
- sa / sa
- admin / admin
- user / password

**返回信息**:
- ✅ 成功: 凭据 + 数据库列表 + 版本信息
- ❌ 失败: 错误信息

**示例结果**:
```
✅ MSSQL 攻击成功!
🔑 凭据: sa / sa
🗄️ 数据库列表 (4个):
  - master
  - tempdb
  - model
  - msdb
版本: Microsoft SQL Server 2019
MSSQL登录成功! 发现 4 个数据库
```

**依赖**: 需要安装pymssql
```bash
pip install pymssql
```

---

## 🔧 依赖安装

### 全部安装（推荐）
```bash
pip install paramiko pymysql psycopg2-binary pymssql
```

### 按需安装
```bash
# SSH攻击
pip install paramiko

# MySQL攻击
pip install pymysql

# PostgreSQL攻击
pip install psycopg2-binary

# MSSQL攻击
pip install pymssql
```

### 检查依赖
运行测试脚本检查哪些依赖缺失：
```bash
cd backend
python test_port_attacks.py
```

---

## 🎮 实战演练

### 场景1: HTB Meow靶机 (Telnet)
```
目标: 10.129.98.105
端口: 23 (Telnet)

步骤:
1. 扫描: 输入IP → 选择"HTB模式" → 开始扫描
2. 等待: 发现端口23
3. 攻击: 点击"🔥 一键攻击"
4. 结果: 获取FLAG

预期结果:
✅ Telnet 攻击成功!
🚩 FLAG: b40abdfe23665f766f9c61ecba8a4c19
🔑 凭据: root / (空)
```

### 场景2: FTP服务器
```
目标: 192.168.1.100
端口: 21 (FTP)

步骤:
1. 扫描目标
2. 发现端口21
3. 点击"一键攻击"
4. 查看文件列表

可能结果:
- 匿名登录成功 → 查看公开文件
- 弱密码破解成功 → 获取完整访问权限
- 所有尝试失败 → 需要更强的字典
```

### 场景3: 数据库服务器
```
目标: 192.168.1.200
端口: 3306 (MySQL)

步骤:
1. 扫描目标
2. 发现端口3306
3. 点击"一键攻击"
4. 查看数据库列表

可能结果:
- root空密码 → 完全访问权限
- 弱密码破解 → 获取数据库列表
- 失败 → 密码较强或有防护
```

---

## ⚠️ 常见问题

### Q1: 点击攻击按钮没反应？
**A**: 检查：
1. 服务器是否正在运行 (python main.py)
2. 浏览器控制台是否有错误 (F12)
3. 目标IP是否正确

### Q2: 显示"需要安装xxx库"？
**A**: 安装对应的依赖：
```bash
pip install paramiko  # SSH
pip install pymysql   # MySQL
pip install psycopg2-binary  # PostgreSQL
pip install pymssql   # MSSQL
```

### Q3: 攻击一直超时？
**A**: 可能原因：
1. 目标主机不可达
2. 端口被防火墙阻止
3. 网络延迟较高 → 增加timeout参数

### Q4: 所有密码都失败？
**A**: 可能原因：
1. 目标使用强密码
2. 目标有防暴力破解机制
3. 需要更大的密码字典

### Q5: 如何自定义密码字典？
**A**: 修改对应的API文件：
- FTP: `backend/ftp_api.py` → `exploit_ftp()` 函数
- SSH: `backend/ssh_api.py` → `exploit_ssh()` 函数
- 数据库: `backend/database_api.py` → 对应函数

---

## 🔒 安全提示

### ⚠️ 法律警告
- 仅用于授权的渗透测试
- 不要攻击未经授权的目标
- 违法使用后果自负

### 🛡️ 防护建议
如果你是管理员，防止这些攻击：

1. **禁用弱密码**
   - 使用强密码策略
   - 定期更换密码
   - 禁用默认账户

2. **限制访问**
   - 使用防火墙限制IP
   - 只允许必要的端口
   - 使用VPN访问

3. **启用防护**
   - 安装fail2ban
   - 限制登录尝试次数
   - 启用日志监控

4. **使用密钥认证**
   - SSH使用密钥而非密码
   - 禁用密码登录
   - 使用多因素认证

---

## 📊 性能说明

### 攻击速度
- Telnet: ~5秒 (4个密码)
- FTP: ~10秒 (匿名 + 20个密码组合)
- SSH: ~15秒 (25个密码组合)
- MySQL: ~10秒 (28个密码组合)

### 超时设置
- 默认: 10秒
- HTB靶机建议: 15秒
- 本地网络: 5秒

### 并发限制
- 当前: 串行攻击（安全但慢）
- 可优化: 并发攻击（快但可能触发防护）

---

## 🎉 总结

现在你可以：

1. ✅ 扫描目标主机
2. ✅ 自动识别可攻击端口
3. ✅ 一键发起攻击
4. ✅ 查看详细结果
5. ✅ 获取凭据/FLAG/文件/数据库

**从扫描到攻击，只需要点击两次！**

---

## 📝 下一步

想要更多功能？可以：

1. 添加更多协议 (RDP/SMB/Redis/MongoDB)
2. 支持自定义字典
3. 添加攻击历史记录
4. 生成渗透测试报告
5. 集成更多漏洞利用

**祝你渗透测试顺利！** 🚀
