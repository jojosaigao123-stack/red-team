# 🎯 HackTheBox Web渗透模块指南

## 📋 什么是HackTheBox

HackTheBox (HTB) 是全球最大的网络安全学习平台之一，提供：
- 真实的渗透测试环境
- 从入门到专家的靶机
- Web应用渗透专项训练
- 官方认证和排名系统

---

## 🌐 如何找到Web渗透模块

### 方法1: 官网直接访问

1. **访问官网**: https://www.hackthebox.com
2. **注册账号**: 免费注册（需要邀请码或解题）
3. **登录后台**: https://app.hackthebox.com

### 方法2: Web专项训练路径

#### 🎯 Starting Point (新手入门)
- **地址**: https://app.hackthebox.com/starting-point
- **特点**: 
  - 完全免费
  - 有详细教程
  - 包含Web漏洞靶机
- **推荐靶机**:
  - Archetype (SQL注入)
  - Oopsie (Web认证绕过)
  - Vaccine (SQL注入 + 文件上传)

#### 🎓 Tracks (学习路径)
- **地址**: https://app.hackthebox.com/tracks
- **Web专项路径**:
  - **Beginner Track** - 新手Web漏洞
  - **OWASP Top 10** - OWASP十大漏洞
  - **Web Exploitation** - Web渗透专项
  - **Bug Bounty Hunter** - 漏洞赏金猎人

#### 🏆 Machines (靶机)
- **地址**: https://app.hackthebox.com/machines
- **筛选Web靶机**:
  1. 点击 "Machines"
  2. 使用标签筛选: `Web`
  3. 按难度排序: Easy → Medium → Hard

#### 🧩 Challenges (挑战)
- **地址**: https://app.hackthebox.com/challenges
- **Web分类**:
  - SQL Injection
  - XSS (跨站脚本)
  - SSRF (服务端请求伪造)
  - XXE (XML外部实体注入)
  - File Upload (文件上传)
  - Authentication Bypass (认证绕过)
  - Command Injection (命令注入)

---

## 🎯 推荐的Web渗透靶机

### 入门级 (Easy)

#### 1. **Oopsie**
- **类型**: Web认证绕过
- **技能**: Cookie篡改、权限提升
- **地址**: Starting Point系列
- **学习点**: 
  - Cookie操作
  - 用户权限绕过
  - 文件上传漏洞

#### 2. **Vaccine**
- **类型**: SQL注入 + 文件上传
- **技能**: SQLi、文件上传、命令注入
- **地址**: Starting Point系列
- **学习点**:
  - SQL注入基础
  - 文件上传绕过
  - 命令执行

#### 3. **Unified**
- **类型**: Log4Shell (CVE-2021-44228)
- **技能**: CVE利用、JNDI注入
- **地址**: Starting Point系列
- **学习点**:
  - Log4j漏洞利用
  - JNDI注入
  - 反序列化

### 中级 (Medium)

#### 4. **Shoppy**
- **类型**: NoSQL注入
- **技能**: MongoDB注入、Docker逃逸
- **学习点**:
  - NoSQL注入技巧
  - 密码破解
  - 容器逃逸

#### 5. **Precious**
- **类型**: 命令注入
- **技能**: Ruby命令注入、YAML反序列化
- **学习点**:
  - 命令注入绕过
  - 反序列化漏洞
  - 依赖库漏洞

#### 6. **Photobomb**
- **类型**: 命令注入
- **技能**: 参数污染、命令注入
- **学习点**:
  - HTTP参数污染
  - 命令注入技巧
  - 环境变量劫持

### 高级 (Hard)

#### 7. **Timing**
- **类型**: 时间盲注
- **技能**: SQL时间盲注、LFI
- **学习点**:
  - 高级SQL注入
  - 本地文件包含
  - 复杂利用链

---

## 🛠️ 如何开始

### 步骤1: 注册账号

1. 访问: https://www.hackthebox.com
2. 点击 "Join Now"
3. 完成注册（可能需要解一个简单的题目获取邀请码）

### 步骤2: 选择学习路径

#### 选项A: Starting Point (推荐新手)
```
1. 登录后访问: https://app.hackthebox.com/starting-point
2. 按顺序完成靶机（有详细教程）
3. 每个靶机都有视频讲解
```

#### 选项B: Tracks (系统学习)
```
1. 访问: https://app.hackthebox.com/tracks
2. 选择 "OWASP Top 10" 或 "Web Exploitation"
3. 按路径顺序学习
```

#### 选项C: Challenges (专项训练)
```
1. 访问: https://app.hackthebox.com/challenges
2. 筛选 "Web" 分类
3. 从 "Very Easy" 开始
```

### 步骤3: 连接VPN

```bash
# 1. 下载VPN配置文件
# 在 HTB 网站 -> Settings -> VPN Access -> Download VPN

# 2. 连接VPN (Linux/Mac)
sudo openvpn your-vpn-file.ovpn

# 3. 连接VPN (Windows)
# 使用 OpenVPN GUI 导入配置文件
```

### 步骤4: 启动靶机

```
1. 在靶机页面点击 "Spawn Machine"
2. 等待靶机启动（约1-2分钟）
3. 获得靶机IP地址
4. 开始渗透测试
```

---

## 🎓 Web渗透学习路径

### 阶段1: 基础入门 (1-2周)

**目标**: 了解基本Web漏洞

**靶机列表**:
1. Oopsie (认证绕过)
2. Vaccine (SQL注入)
3. Unified (Log4Shell)

**学习内容**:
- HTTP协议基础
- Cookie和Session
- SQL注入基础
- 文件上传漏洞
- 命令注入基础

**工具**:
- Burp Suite
- SQLMap
- Gobuster
- Nmap

### 阶段2: 进阶提升 (2-4周)

**目标**: 掌握常见Web漏洞

**靶机列表**:
1. Shoppy (NoSQL注入)
2. Photobomb (命令注入)
3. Precious (反序列化)

**学习内容**:
- NoSQL注入
- XXE注入
- SSRF漏洞
- 反序列化漏洞
- 文件包含漏洞

**工具**:
- Burp Suite Pro
- FFUF
- Wfuzz
- Metasploit

### 阶段3: 高级挑战 (1-2个月)

**目标**: 复杂漏洞利用链

**靶机列表**:
1. Timing (时间盲注)
2. 其他Hard难度靶机

**学习内容**:
- 高级SQL注入
- 复杂利用链
- 0day漏洞利用
- 自动化脚本编写

---

## 🔧 必备工具

### 1. Burp Suite
```bash
# 下载地址
https://portswigger.net/burp/communitydownload

# 功能
- HTTP代理
- 请求拦截和修改
- 漏洞扫描
- 爆破攻击
```

### 2. SQLMap
```bash
# 安装
sudo apt install sqlmap

# 使用
sqlmap -u "http://target.htb/page?id=1" --dbs
```

### 3. Gobuster
```bash
# 安装
sudo apt install gobuster

# 目录扫描
gobuster dir -u http://target.htb -w /usr/share/wordlists/dirb/common.txt
```

### 4. FFUF
```bash
# 安装
go install github.com/ffuf/ffuf@latest

# 使用
ffuf -u http://target.htb/FUZZ -w wordlist.txt
```

---

## 📚 推荐的Web Challenges

### Very Easy

1. **Emdee five for life**
   - 类型: 自动化
   - 技能: Python脚本、MD5

2. **Templated**
   - 类型: SSTI (服务端模板注入)
   - 技能: Jinja2模板注入

3. **Gunship**
   - 类型: 原型链污染
   - 技能: JavaScript原型链

### Easy

4. **Baby SQL**
   - 类型: SQL注入
   - 技能: 基础SQLi

5. **Baby Auth**
   - 类型: JWT伪造
   - 技能: JWT漏洞

6. **Baby XSS**
   - 类型: XSS
   - 技能: 跨站脚本

### Medium

7. **Toxic**
   - 类型: PHP反序列化
   - 技能: 反序列化漏洞

8. **Phonebook**
   - 类型: LDAP注入
   - 技能: LDAP注入

---

## 💡 学习技巧

### 1. 先看Writeup
- 对于新手，建议先看官方Writeup
- 理解思路后再自己实践
- 逐步减少对Writeup的依赖

### 2. 做笔记
- 记录每个靶机的解题思路
- 整理常用命令和工具
- 建立自己的知识库

### 3. 加入社区
- HTB Discord: https://discord.gg/hackthebox
- HTB Forums: https://forum.hackthebox.com
- Reddit: r/hackthebox

### 4. 定期练习
- 每周至少完成1-2个靶机
- 参加HTB的CTF比赛
- 尝试不同类型的漏洞

---

## 🎯 快速开始清单

### 今天就开始！

- [ ] 1. 注册HTB账号
- [ ] 2. 下载并连接VPN
- [ ] 3. 完成Starting Point第一个靶机
- [ ] 4. 安装Burp Suite
- [ ] 5. 加入HTB Discord社区
- [ ] 6. 阅读第一个Writeup
- [ ] 7. 尝试第一个Web Challenge

---

## 🔗 重要链接

### 官方资源
- **官网**: https://www.hackthebox.com
- **平台**: https://app.hackthebox.com
- **学院**: https://academy.hackthebox.com
- **论坛**: https://forum.hackthebox.com
- **Discord**: https://discord.gg/hackthebox

### 学习资源
- **Starting Point**: https://app.hackthebox.com/starting-point
- **Tracks**: https://app.hackthebox.com/tracks
- **Challenges**: https://app.hackthebox.com/challenges
- **Machines**: https://app.hackthebox.com/machines

### Writeup资源
- **官方Writeup**: 完成靶机后解锁
- **0xdf Blog**: https://0xdf.gitlab.io
- **IppSec YouTube**: https://www.youtube.com/c/ippsec

---

## 💰 费用说明

### 免费内容
- ✅ Starting Point (完全免费)
- ✅ 部分Retired Machines
- ✅ 部分Challenges
- ✅ 社区论坛

### VIP会员 ($14/月)
- ✅ 所有Retired Machines
- ✅ 所有Challenges
- ✅ 官方Writeup
- ✅ 专属VPN服务器
- ✅ 无需排队启动靶机

### VIP+ ($22/月)
- ✅ VIP所有功能
- ✅ HTB Academy课程折扣
- ✅ 专属Discord频道

**建议**: 新手先用免费内容学习，熟悉后再考虑VIP

---

## 🎉 总结

### 为什么选择HackTheBox？

1. ✅ **真实环境** - 不是模拟，是真实的渗透测试
2. ✅ **系统学习** - 从入门到专家的完整路径
3. ✅ **社区活跃** - 全球最大的安全社区
4. ✅ **持续更新** - 每周新靶机和挑战
5. ✅ **职业认证** - CPTS等专业认证

### 开始你的Web渗透之旅！

```bash
# 第一步
1. 访问 https://www.hackthebox.com
2. 注册账号
3. 开始 Starting Point

# 第二步
1. 完成前3个靶机
2. 学习基础工具
3. 加入社区

# 第三步
1. 尝试Web Challenges
2. 参加CTF比赛
3. 获得认证
```

---

**🚀 现在就开始你的HackTheBox之旅吧！**

访问: https://www.hackthebox.com
