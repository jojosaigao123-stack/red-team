# Java后端漏洞测试靶站

## 🎯 推荐的Java靶站

### 1. **WebGoat** ⭐⭐⭐⭐⭐ (最推荐)
- **URL**: https://github.com/WebGoat/WebGoat
- **技术栈**: Spring Boot + Java
- **特点**: 
  - OWASP官方项目
  - 包含各种Java Web漏洞
  - 有详细的教程和解释
  - 支持本地部署
- **包含漏洞**:
  - SQL注入
  - XSS
  - CSRF
  - XXE
  - 不安全的反序列化
  - JWT漏洞
  - Spring相关漏洞
- **部署方式**:
  ```bash
  # Docker部署（最简单）
  docker run -p 8080:8080 -p 9090:9090 webgoat/webgoat
  
  # 访问
  http://localhost:8080/WebGoat
  ```

### 2. **DVWA (Damn Vulnerable Web Application)**
- **URL**: http://www.dvwa.co.uk/
- **技术栈**: PHP（但有Java版本）
- **Java版本**: https://github.com/appsecco/dvja
- **特点**:
  - 经典的漏洞靶场
  - 多个难度级别
  - 包含常见Web漏洞
- **部署**:
  ```bash
  docker run -p 8080:8080 appsecco/dvja
  ```

### 3. **VulnHub - Java靶机**
- **URL**: https://www.vulnhub.com/
- **搜索**: "Java" 或 "Spring"
- **推荐靶机**:
  - **Vulnerable Java Application**: 专门的Java漏洞应用
  - **Spring Boot Vulnerable**: Spring Boot漏洞演示

### 4. **在线Java靶站** 🌐

#### A. **Juice Shop** (有Java后端版本)
- **URL**: https://juice-shop.herokuapp.com/
- **技术栈**: Node.js (但有Java移植版)
- **特点**: OWASP Top 10 漏洞

#### B. **HackTheBox - Java靶机**
- **URL**: https://www.hackthebox.com/
- **需要**: 注册账号
- **搜索**: Java相关靶机

### 5. **本地搭建 - Vulnerable Spring Boot App**
```bash
# 克隆项目
git clone https://github.com/pyn3rd/Spring-Boot-Vulnerable-Application.git
cd Spring-Boot-Vulnerable-Application

# 运行
mvn spring-boot:run

# 访问
http://localhost:8080
```

**包含漏洞**:
- SQL注入
- XSS
- SSRF
- XXE
- 不安全的反序列化
- Spring Actuator暴露

### 6. **Vulhub - Java漏洞环境** ⭐⭐⭐⭐
- **URL**: https://github.com/vulhub/vulhub
- **特点**: 
  - 大量真实CVE漏洞环境
  - Docker一键部署
  - 包含很多Java框架漏洞
- **Java相关漏洞环境**:
  - Struts2 系列漏洞
  - Spring Boot Actuator
  - Fastjson 反序列化
  - Shiro 反序列化
  - Tomcat 漏洞
  - Jenkins 漏洞

**部署示例**:
```bash
# 克隆项目
git clone https://github.com/vulhub/vulhub.git
cd vulhub

# 启动Struts2漏洞环境
cd struts2/s2-045
docker-compose up -d

# 访问
http://localhost:8080
```

## 🔍 推荐测试顺序

### 第一步：WebGoat (最适合测试)
```bash
docker run -p 8080:8080 webgoat/webgoat
```
**测试URL**: http://localhost:8080/WebGoat

**为什么推荐**:
- ✅ 包含完整的Java Web漏洞
- ✅ 有Spring Boot特征（你的扫描器能检测到）
- ✅ 有SQL注入、XSS、CSRF等
- ✅ 有详细的漏洞说明

### 第二步：Vulhub (测试CVE检测)
```bash
# 测试Struts2漏洞
cd vulhub/struts2/s2-045
docker-compose up -d
```
**测试URL**: http://localhost:8080

**为什么推荐**:
- ✅ 真实的CVE漏洞
- ✅ 测试你的CVE数据库
- ✅ 包含Struts2、Spring等框架

### 第三步：自建Spring Boot靶站
```bash
git clone https://github.com/pyn3rd/Spring-Boot-Vulnerable-Application.git
cd Spring-Boot-Vulnerable-Application
mvn spring-boot:run
```

## 📊 你的扫描器应该能检测到的内容

### 对于WebGoat (Spring Boot):
```
✅ 技术栈检测:
   - Server: Tomcat/9.x
   - Language: Java
   - Framework: Spring Boot
   - Cookie: JSESSIONID

✅ 漏洞检测:
   - SQL注入 (多个页面)
   - XSS (多个页面)
   - CSRF (某些表单)
   - XXE (XML处理页面)
   - 不安全的反序列化
   - JWT漏洞
   - Spring Actuator暴露 (/actuator/*)

✅ CVE检测:
   - Spring Boot CVE (如果版本较老)
   - Tomcat CVE (如果版本较老)
```

### 对于Vulhub Struts2:
```
✅ 技术栈检测:
   - Framework: Struts2
   - Language: Java
   - Server: Tomcat

✅ CVE检测:
   - CVE-2017-5638 (S2-045)
   - CVE-2018-11776 (S2-057)
   - 等等
```

## 🚀 快速测试命令

### 测试WebGoat:
```bash
# 1. 启动WebGoat
docker run -d -p 8080:8080 webgoat/webgoat

# 2. 等待启动（约30秒）
sleep 30

# 3. 在你的扫描器中输入
http://localhost:8080/WebGoat
```

### 测试Vulhub Struts2:
```bash
# 1. 启动Struts2靶站
cd vulhub/struts2/s2-045
docker-compose up -d

# 2. 在你的扫描器中输入
http://localhost:8080
```

## 📝 测试检查清单

扫描完成后，检查是否检测到：

### ✅ 技术栈识别
- [ ] 识别出Java语言
- [ ] 识别出Spring/Struts2框架
- [ ] 识别出Tomcat服务器
- [ ] 识别出JSESSIONID Cookie

### ✅ 漏洞检测
- [ ] SQL注入参数
- [ ] XSS参数
- [ ] CSRF表单
- [ ] 敏感路径 (/actuator, /druid)

### ✅ CVE检测
- [ ] Spring Boot CVE
- [ ] Struts2 CVE
- [ ] Tomcat CVE

### ✅ 安全配置
- [ ] 安全响应头缺失
- [ ] Cookie安全属性
- [ ] 版本信息泄露

## 🎓 学习资源

1. **OWASP Top 10**: https://owasp.org/www-project-top-ten/
2. **Java安全编码**: https://www.oracle.com/java/technologies/javase/seccodeguide.html
3. **Spring Security**: https://spring.io/projects/spring-security
4. **Struts2漏洞**: https://cwiki.apache.org/confluence/display/WW/Security+Bulletins

## ⚠️ 注意事项

1. **仅用于学习**: 这些靶站仅用于学习和测试，不要用于非法用途
2. **本地部署**: 建议在本地Docker环境中部署，不要暴露到公网
3. **及时清理**: 测试完成后及时停止和删除容器
4. **合法授权**: 只扫描你有权限的目标

## 🔧 故障排除

### WebGoat启动慢
```bash
# 查看日志
docker logs -f <container_id>

# 等待看到 "Started WebGoat"
```

### 端口冲突
```bash
# 修改端口映射
docker run -p 9090:8080 webgoat/webgoat

# 访问
http://localhost:9090/WebGoat
```

### Vulhub启动失败
```bash
# 检查Docker和docker-compose版本
docker --version
docker-compose --version

# 重新拉取镜像
docker-compose pull
docker-compose up -d
```
