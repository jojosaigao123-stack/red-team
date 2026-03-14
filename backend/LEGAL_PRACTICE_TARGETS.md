# 🎯 合法渗透测试靶场推荐

## ⭐ 强烈推荐（最适合练习）

### 1. DVWA (Damn Vulnerable Web Application) ⭐⭐⭐⭐⭐
**最推荐！包含所有常见漏洞**

**特点**:
- ✅ 完全免费
- ✅ 本地搭建，100%合法
- ✅ 包含所有常见Web漏洞
- ✅ 有难度等级（Low/Medium/High/Impossible）
- ✅ 中文教程丰富

**包含的漏洞**:
- SQL注入（所有类型）
- XSS（反射型、存储型、DOM型）
- CSRF
- 文件上传
- 文件包含
- 命令注入
- 暴力破解
- 不安全的验证码
- SQL盲注
- XSS（DOM）
- CSP绕过

**快速搭建**:
```bash
# 方法1: Docker（最简单）
docker run --rm -it -p 80:80 vulnerables/web-dvwa

# 访问: http://localhost
# 默认账号: admin / password
```

**手动搭建**:
```bash
# 1. 下载
git clone https://github.com/digininja/DVWA.git
cd DVWA

# 2. 配置
cp config/config.inc.php.dist config/config.inc.php

# 3. 使用XAMPP/WAMP运行
# 或使用PHP内置服务器
php -S localhost:8080
```

---

### 2. WebGoat ⭐⭐⭐⭐⭐
**OWASP官方项目，教学最好**

**特点**:
- ✅ OWASP官方维护
- ✅ 交互式教学
- ✅ 每个漏洞都有详细说明
- ✅ 自动评分系统
- ✅ 适合系统学习

**快速搭建**:
```bash
# 方法1: Docker
docker run -p 8080:8080 -p 9090:9090 webgoat/webgoat

# 访问: http://localhost:8080/WebGoat
```

**方法2: JAR包**:
```bash
# 下载
wget https://github.com/WebGoat/WebGoat/releases/download/v2023.8/webgoat-2023.8.jar

# 运行
java -jar webgoat-2023.8.jar

# 访问: http://localhost:8080/WebGoat
```

---

### 3. bWAPP (Buggy Web Application) ⭐⭐⭐⭐
**漏洞最多的靶场（100+漏洞）**

**特点**:
- ✅ 100多个漏洞
- ✅ 覆盖OWASP Top 10
- ✅ 有详细的漏洞说明
- ✅ 适合深度练习

**快速搭建**:
```bash
# Docker
docker run -d -p 80:80 raesene/bwapp

# 访问: http://localhost
# 默认账号: bee / bug
```

---

### 4. Mutillidae II ⭐⭐⭐⭐
**OWASP项目，漏洞丰富**

**特点**:
- ✅ OWASP Top 10全覆盖
- ✅ 有视频教程
- ✅ 适合初学者

**快速搭建**:
```bash
# Docker
docker run -d -p 80:80 -p 3306:3306 citizenstig/nowasp

# 访问: http://localhost
```

---

## 🌐 在线靶场（无需搭建）

### 5. HackTheBox ⭐⭐⭐⭐⭐
**最专业的渗透测试平台**

**网址**: https://www.hackthebox.com

**特点**:
- ✅ 完全合法
- ✅ 真实的渗透测试环境
- ✅ 有排名系统
- ✅ 社区活跃
- ✅ 有免费和付费版本

**免费内容**:
- Starting Point（新手教程）
- 部分退役的机器
- CTF挑战

**付费版本** ($14/月):
- 所有活跃机器
- Pro Labs
- 完整的学习路径

---

### 6. TryHackMe ⭐⭐⭐⭐⭐
**最适合初学者的平台**

**网址**: https://tryhackme.com

**特点**:
- ✅ 交互式学习
- ✅ 从零开始的教程
- ✅ 有中文社区
- ✅ 免费内容丰富

**推荐路径**:
1. Complete Beginner
2. Web Fundamentals
3. Offensive Pentesting

---

### 7. PortSwigger Web Security Academy ⭐⭐⭐⭐⭐
**Burp Suite官方学习平台**

**网址**: https://portswigger.net/web-security

**特点**:
- ✅ 完全免费
- ✅ 最专业的Web安全教程
- ✅ 每个漏洞都有实验室
- ✅ 有证书

**包含的主题**:
- SQL注入
- XSS
- CSRF
- XXE
- SSRF
- 文件上传
- 访问控制
- 认证漏洞
- WebSockets
- 等等...

---

### 8. PentesterLab ⭐⭐⭐⭐
**专注于Web渗透**

**网址**: https://pentesterlab.com

**特点**:
- ✅ 专业的Web渗透课程
- ✅ 有免费和付费内容
- ✅ 实战导向

---

## 🏆 CTF平台（比赛和练习）

### 9. CTFtime
**网址**: https://ctftime.org
- 全球CTF比赛日历
- 可以参加各种合法比赛

### 10. PicoCTF
**网址**: https://picoctf.org
- 适合初学者的CTF
- 完全免费

---

## 💻 本地搭建完整靶场环境

### 推荐方案: Docker Compose 一键搭建

创建 `docker-compose.yml`:

```yaml
version: '3'
services:
  # DVWA
  dvwa:
    image: vulnerables/web-dvwa
    ports:
      - "8001:80"
    
  # WebGoat
  webgoat:
    image: webgoat/webgoat
    ports:
      - "8002:8080"
      - "9090:9090"
  
  # bWAPP
  bwapp:
    image: raesene/bwapp
    ports:
      - "8003:80"
  
  # Mutillidae
  mutillidae:
    image: citizenstig/nowasp
    ports:
      - "8004:80"
```

**启动所有靶场**:
```bash
docker-compose up -d
```

**访问**:
- DVWA: http://localhost:8001
- WebGoat: http://localhost:8002/WebGoat
- bWAPP: http://localhost:8003
- Mutillidae: http://localhost:8004

---

## 🎯 学习路径推荐

### 第1阶段: 基础（1-2周）
1. **DVWA** - Low难度
   - 学习所有基础漏洞
   - 理解原理

2. **WebGoat** - 前5个模块
   - 系统学习理论

### 第2阶段: 进阶（2-4周）
1. **DVWA** - Medium/High难度
   - 学习绕过防护

2. **PortSwigger Academy**
   - 完成所有实验室

3. **TryHackMe**
   - Complete Beginner路径

### 第3阶段: 实战（持续）
1. **HackTheBox**
   - Starting Point
   - Easy难度机器

2. **参加CTF比赛**
   - 积累实战经验

---

## 📚 配套工具

### 必备工具:
```bash
# Burp Suite Community（免费）
# 下载: https://portswigger.net/burp/communitydownload

# sqlmap
pip install sqlmap

# Nikto
apt install nikto

# Nmap
apt install nmap

# Metasploit（可选）
# 下载: https://www.metasploit.com
```

---

## ⚠️ 重要提醒

### ✅ 合法的:
- 在这些靶场上进行任何测试
- 使用任何工具和技术
- 分享你的学习成果

### ❌ 违法的:
- 对真实网站进行未授权测试
- 即使是"测试"也不行
- 即使发现漏洞也要先获得授权

---

## 🚀 快速开始（推荐）

**最简单的方式 - DVWA**:

```bash
# 1. 安装Docker（如果还没有）
# Windows: 下载Docker Desktop
# Mac: 下载Docker Desktop
# Linux: sudo apt install docker.io

# 2. 运行DVWA
docker run --rm -it -p 80:80 vulnerables/web-dvwa

# 3. 打开浏览器
# 访问: http://localhost

# 4. 登录
# 用户名: admin
# 密码: password

# 5. 点击 "Create / Reset Database"

# 6. 开始练习！
```

---

## 📖 学习资源

### 中文资源:
- DVWA中文教程: https://www.freebuf.com/articles/web/123779.html
- SQL注入教程: https://www.sqlinjection.net/
- 先知社区: https://xz.aliyun.com/

### 英文资源:
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- HackTricks: https://book.hacktricks.xyz/
- PayloadsAllTheThings: https://github.com/swisskyrepo/PayloadsAllTheThings

---

## 🎯 总结

**最推荐的组合**:
1. **本地**: DVWA（Docker）- 快速上手
2. **在线**: PortSwigger Academy - 系统学习
3. **进阶**: HackTheBox - 实战练习

**开始步骤**:
```bash
# 1. 安装Docker
# 2. 运行DVWA
docker run --rm -it -p 80:80 vulnerables/web-dvwa

# 3. 访问 http://localhost
# 4. 开始学习！
```

**这些都是100%合法的，可以放心练习！** 🎉
