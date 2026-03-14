# Redis Shell已添加 ✅

## 🎯 新增功能

为Redis攻击成功后添加了两个按钮：

1. **🖥️ Redis命令执行** - Redis Shell，可以执行任何Redis命令
2. **💀 获取系统Shell** - 利用工具，通过SSH公钥或Crontab获取系统Shell

---

## 🖥️ Redis Shell功能

### 界面特性

**顶部信息栏**:
- Redis版本
- 操作系统
- Keys数量

**快捷命令按钮**:
- INFO - 查看服务器信息
- KEYS * - 列出所有键
- DBSIZE - 数据库大小
- CONFIG GET dir - 获取工作目录
- CONFIG GET dbfilename - 获取数据库文件名
- CONFIG GET requirepass - 获取密码配置

**命令输入**:
- 支持所有Redis命令
- 按Enter键快速执行
- 实时显示执行结果
- 命令历史显示

**常用命令参考**:
- 键值操作 (GET, SET, DEL, EXISTS, KEYS)
- 信息查询 (INFO, DBSIZE, CONFIG GET, CLIENT LIST)
- 配置修改 (CONFIG SET)
- 持久化 (SAVE, BGSAVE)

---

## 💀 获取系统Shell功能

### 方法1: SSH公钥写入

**步骤**:
1. 生成SSH密钥对: `ssh-keygen -t rsa`
2. 复制公钥内容
3. 选择目标用户 (root/ubuntu/admin/user)
4. 粘贴公钥
5. 点击"执行SSH公钥写入"
6. 使用私钥SSH登录: `ssh user@target`

**原理**:
- 通过Redis的CONFIG SET修改工作目录
- 将公钥写入 ~/.ssh/authorized_keys
- 恢复原配置

### 方法2: Crontab定时任务

**步骤**:
1. 输入你的IP地址
2. 设置监听端口 (默认4444)
3. 在本地监听: `nc -lvnp 4444`
4. 点击"执行Crontab写入"
5. 等待1分钟，获得反弹Shell

**原理**:
- 通过Redis的CONFIG SET修改工作目录
- 写入定时任务到 /var/spool/cron/root
- 每分钟执行反弹Shell命令
- 恢复原配置

---

## 🚀 使用流程

### 1. 攻击Redis

```
扫描 → 发现6379端口 → 点击"一键攻击" → 攻击成功
```

### 2. 执行Redis命令

```
点击"🖥️ Redis命令执行" → 输入命令 → 查看结果
```

**示例命令**:
```redis
INFO
KEYS *
GET somekey
CONFIG GET dir
DBSIZE
```

### 3. 获取系统Shell

**方法A - SSH公钥** (推荐):
```
点击"💀 获取系统Shell" → 选择"SSH公钥写入" → 
粘贴公钥 → 执行 → SSH登录
```

**方法B - Crontab**:
```
点击"💀 获取系统Shell" → 选择"Crontab定时任务" → 
输入IP和端口 → 本地监听 → 执行 → 等待反弹Shell
```

---

## 📊 界面效果

### Redis Shell界面

```
┌─────────────────────────────────────────────────────┐
│ 🖥️ Redis Shell - 192.168.1.100:6379           [×] │
├─────────────────────────────────────────────────────┤
│ 版本: 6.2.6    操作系统: Linux    Keys: 1234      │
├─────────────────────────────────────────────────────┤
│ 快捷命令:                                           │
│ [INFO] [KEYS *] [DBSIZE] [CONFIG GET dir] ...     │
├─────────────────────────────────────────────────────┤
│ Redis命令: [GET key________________] [▶️ 执行] [清空]│
├─────────────────────────────────────────────────────┤
│ Redis Shell 已连接                                  │
│ 主机: 192.168.1.100:6379                           │
│ 认证: 无密码                                        │
│                                                     │
│ > INFO                                              │
│ redis_version:6.2.6                                 │
│ os:Linux                                            │
│ ...                                                 │
│                                                     │
│ > KEYS *                                            │
│ ['user:1', 'session:abc', 'cache:data']           │
└─────────────────────────────────────────────────────┘
```

### 获取Shell界面

```
┌─────────────────────────────────────────────────────┐
│ 💀 Redis利用工具 - 192.168.1.100:6379         [×] │
├─────────────────────────────────────────────────────┤
│ ⚠️ Redis未授权访问 - 可以获取Shell                │
│ • 写入SSH公钥 - 最可靠的方法                       │
│ • 写入Crontab定时任务 - 反弹Shell                  │
│ • 主从复制RCE - 加载恶意模块                       │
├─────────────────────────────────────────────────────┤
│ ┌──────────────┐  ┌──────────────┐                │
│ │   🔑         │  │   ⏰         │                │
│ │ SSH公钥写入  │  │ Crontab定时  │                │
│ │ 最可靠的方法 │  │ 反弹Shell    │                │
│ └──────────────┘  └──────────────┘                │
├─────────────────────────────────────────────────────┤
│ 🔑 SSH公钥写入                                      │
│ 目标用户: [root ▼]                                 │
│ SSH公钥: [ssh-rsa AAAA...___________________]      │
│ 💡 提示: 使用 ssh-keygen -t rsa 生成密钥对        │
│                                                     │
│ [🚀 执行SSH公钥写入]                               │
└─────────────────────────────────────────────────────┘
```

---

## 💡 实战技巧

### Redis Shell技巧

**1. 信息收集**:
```redis
INFO                    # 查看所有信息
CONFIG GET *            # 查看所有配置
KEYS *                  # 列出所有键
DBSIZE                  # 数据库大小
CLIENT LIST             # 客户端列表
```

**2. 数据窃取**:
```redis
KEYS user:*             # 查找用户相关键
GET user:1              # 获取用户数据
KEYS session:*          # 查找会话
GET session:abc         # 获取会话数据
```

**3. 利用准备**:
```redis
CONFIG GET dir          # 获取工作目录
CONFIG GET dbfilename   # 获取数据库文件名
CONFIG GET requirepass  # 检查密码
```

### 获取Shell技巧

**SSH公钥方法**:
- ✅ 最可靠
- ✅ 持久化
- ✅ 不需要等待
- ❌ 需要SSH服务开启
- ❌ 需要目录权限

**Crontab方法**:
- ✅ 不需要SSH
- ✅ 自动执行
- ❌ 需要等待1分钟
- ❌ 需要cron服务运行
- ❌ 需要目录权限

**选择建议**:
- 如果目标开启SSH → 使用SSH公钥
- 如果SSH不可用 → 使用Crontab
- 如果都失败 → 尝试主从复制RCE

---

## 🎯 完整攻击流程

### 场景: HTB靶机Redis未授权访问

**步骤1: 发现和攻击**
```
1. 扫描发现6379端口
2. 点击"一键攻击"
3. 显示"Redis未授权访问成功"
```

**步骤2: 信息收集**
```
4. 点击"🖥️ Redis命令执行"
5. 执行: INFO
6. 执行: CONFIG GET dir
7. 执行: KEYS *
8. 查看是否有敏感数据
```

**步骤3: 获取Shell**
```
9. 点击"💀 获取系统Shell"
10. 选择"SSH公钥写入"
11. 生成密钥: ssh-keygen -t rsa
12. 复制公钥内容
13. 粘贴到界面
14. 点击"执行SSH公钥写入"
15. SSH登录: ssh root@target
16. 拿到Shell！
```

**步骤4: 提权和Flag**
```
17. 查看权限: id
18. 查找flag: find / -name flag.txt
19. 读取flag: cat /root/flag.txt
20. 提交到HTB
```

---

## 📁 修改的文件

### 前端文件
- `src/web/public/app.js`
  - 第3469-3477行: 添加Redis Shell按钮
  - 第1720-1920行: 添加Redis Shell界面和函数

### 后端文件
- `backend/redis_exploit_api.py` - Redis利用API（已存在）
- `backend/main.py` - Redis利用API已注册（已存在）

### 文档文件
- `REDIS_SHELL_ADDED.md` - 本文档

---

## ✅ 总结

### 新增功能
- ✅ Redis Shell - 可以执行任何Redis命令
- ✅ 快捷命令按钮 - 常用命令一键执行
- ✅ 命令历史显示 - 查看执行记录
- ✅ 实时结果显示 - 绿色成功/红色错误
- ✅ 常用命令参考 - 内置命令文档

### 利用功能
- ✅ SSH公钥写入 - 获取持久化Shell
- ✅ Crontab定时任务 - 反弹Shell
- ✅ 详细的执行步骤 - 引导用户操作
- ✅ 友好的错误提示 - 帮助排查问题

### 用户体验
- ✅ 两个按钮清晰分离 - Redis命令 vs 系统Shell
- ✅ 界面美观 - 渐变色背景，清晰布局
- ✅ 操作简单 - 点击按钮即可使用
- ✅ 提示完善 - 每一步都有说明

**功能已完成！现在Redis攻击成功后有两个强大的工具：Redis Shell和获取系统Shell！**
