# CVE无害化验证功能 - 使用文档

## 🎉 功能已实现！

CVE无害化验证功能现已完成，可以通过执行无害命令来验证CVE漏洞的真实存在性，并以webshell风格展示执行结果。

## ✨ 核心功能

### 1. 支持的CVE类型

#### RCE类
- ✅ **CVE-2017-5638** - Struts2 S2-045 RCE
- ✅ **CVE-2018-11776** - Struts2 S2-057 RCE
- ✅ **CVE-2022-22965** - Spring4Shell RCE
- ✅ **CVE-2017-12615** - Tomcat PUT文件上传RCE

#### 反序列化类
- ✅ **CVE-2016-4437** - Apache Shiro反序列化
- ✅ **CVE-2021-44228** - Log4j2 JNDI注入
- ✅ **Fastjson-RCE** - Fastjson反序列化

#### 其他类型
- ✅ **SQL注入** - 通用SQL注入验证
- ✅ **XXE** - 通用XXE验证
- ✅ **SSRF** - Spring Cloud Gateway SSRF
- ✅ **路径遍历** - 通用路径遍历验证

### 2. 无害命令列表

所有验证都使用以下无害命令：

- `whoami` - 查看当前用户
- `pwd` - 查看当前目录
- `hostname` - 查看主机名
- `id` - 查看用户ID
- `echo test` - 回显测试

### 3. Webshell风格界面

```
┌─────────────────────────────────────────────┐
│ 🖥️ CVE验证终端 - CVE-2017-5638             │
│ [清屏] [复制]                               │
├─────────────────────────────────────────────┤
│ root@scanner:~$ whoami [CVE-2017-5638]      │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │ ✅ 执行成功  ⏱️ 0.23s  退出码: 0        │ │
│ │ 可信度: 高                              │ │
│ │                                         │ │
│ │ root                                    │ │
│ │                                         │ │
│ │ 证据: HTTP 200, 输出长度: 5             │ │
│ └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

## 🚀 使用方法

### 方法1: 通过Web界面

1. **扫描网站**
   ```
   http://example.com
   ```

2. **查看CVE漏洞**
   - 扫描完成后，在"漏洞"标签页查看检测到的CVE

3. **点击CVE漏洞**
   - 点击任意CVE漏洞，打开详情弹窗

4. **执行无害化验证**
   - 在弹窗中找到"🔬 CVE无害化验证"区域
   - 点击任意命令按钮（whoami、pwd、hostname、id）
   - 查看webshell风格的执行结果

### 方法2: 通过API

#### 验证CVE漏洞

```bash
curl -X POST http://localhost:8000/api/cve/verify \
  -H "Content-Type: application/json" \
  -d '{
    "cve_id": "CVE-2017-5638",
    "target_url": "http://example.com",
    "command": "whoami"
  }'
```

**响应示例:**
```json
{
  "cve_id": "CVE-2017-5638",
  "vulnerable": true,
  "confidence": "high",
  "command": "whoami",
  "output": "root\n",
  "error": "",
  "execution_time": 0.23,
  "exit_code": 0,
  "evidence": "HTTP 200, 输出长度: 5",
  "timestamp": "2024-01-17T10:30:00Z",
  "raw_response": "root\n"
}
```

#### 获取CVE Exploit代码

```bash
# Python版本
curl http://localhost:8000/api/cve/CVE-2017-5638/exploit?language=python

# Bash版本
curl http://localhost:8000/api/cve/CVE-2017-5638/exploit?language=bash

# PowerShell版本
curl http://localhost:8000/api/cve/CVE-2017-5638/exploit?language=powershell
```

#### 列出所有CVE

```bash
# 列出所有CVE
curl http://localhost:8000/api/cve/list

# 按类型过滤
curl http://localhost:8000/api/cve/list?type=rce

# 搜索CVE
curl http://localhost:8000/api/cve/list?search=struts2
```

#### 查看审计日志

```bash
curl http://localhost:8000/api/cve/audit-logs?limit=100
```

## 🔒 安全特性

### 1. 命令白名单

只允许执行以下安全命令：
- `whoami`, `pwd`, `hostname`, `id`, `uname`
- `echo`, `cat /etc/hostname`, `cat /etc/issue`
- `SELECT @@version`, `SELECT 1+1`

### 2. 危险命令拦截

自动拦截以下危险命令：
- 文件操作: `rm`, `del`, `dd`, `mkfs`, `format`
- 系统操作: `shutdown`, `reboot`, `kill`
- 网络操作: `wget`, `curl`, `nc`
- 数据库操作: `DROP`, `DELETE`, `UPDATE`, `INSERT`

### 3. 速率限制

- 每个用户每分钟最多10次验证请求
- 超过限制将返回429错误

### 4. 审计日志

所有验证操作都会记录完整的审计日志：
- 时间戳
- 用户ID
- 目标URL
- CVE ID
- 执行的命令
- 执行结果

## 📊 测试示例

### 示例1: 测试Struts2 S2-045

**目标**: http://example.com/struts2-showcase/

**步骤**:
1. 扫描目标网站
2. 检测到CVE-2017-5638
3. 点击"执行 whoami"按钮
4. 查看webshell输出

**预期结果**:
```
root@scanner:~$ whoami [CVE-2017-5638]

✅ 执行成功  ⏱️ 0.23s  退出码: 0  可信度: 高

tomcat

证据: HTTP 200, 输出长度: 7
```

### 示例2: 测试Spring4Shell

**目标**: http://example.com/spring-app/

**步骤**:
1. 扫描目标网站
2. 检测到CVE-2022-22965
3. 点击"执行 pwd"按钮
4. 查看webshell输出

**预期结果**:
```
root@scanner:~$ pwd [CVE-2022-22965]

✅ 执行成功  ⏱️ 0.45s  退出码: 0  可信度: 高

/var/www/html

证据: Webshell URL: http://example.com/shell.jsp
```

## 🎯 可信度说明

### 高可信度 (High)
- 命令执行成功
- 输出符合预期格式
- 多个命令交叉验证成功

### 中等可信度 (Medium)
- 命令执行成功但输出异常
- 只有部分命令成功
- 响应时间异常

### 低可信度 (Low)
- 命令执行失败
- 无法解析输出
- 网络错误或超时

## ⚠️ 注意事项

### 1. 授权测试
- ⚠️ 只对有权限的目标进行测试
- ⚠️ 不要用于非法用途
- ⚠️ 遵守网络安全法和相关法律法规

### 2. 测试限制
- 超时时间: 30秒
- 速率限制: 每分钟10次
- 只支持无害命令

### 3. 结果解读
- "漏洞确认"表示检测到明确证据
- "无法确认"需要人工进一步验证
- "未发现漏洞"不代表100%安全

## 🔧 故障排除

### 问题1: 命令执行失败

**可能原因**:
- 目标不存在该CVE漏洞
- 网络连接问题
- 目标有WAF防护

**解决方法**:
- 确认目标确实存在该漏洞
- 检查网络连接
- 尝试其他命令

### 问题2: 速率限制

**错误信息**: "速率限制：每60秒最多10次请求"

**解决方法**:
- 等待60秒后重试
- 减少验证频率

### 问题3: 命令被拦截

**错误信息**: "命令包含危险关键词: xxx"

**解决方法**:
- 只使用白名单中的命令
- 不要尝试执行危险命令

## 📚 技术架构

### 后端组件

1. **CVE Exploit数据库** (`backend/cve_exploits.py`)
   - 存储各种CVE的exploit模板
   - 支持参数化payload生成

2. **Exploit执行引擎** (`backend/exploit_executor.py`)
   - 执行各类exploit
   - 解析命令执行结果

3. **安全过滤器** (`backend/security_filter.py`)
   - 命令白名单验证
   - 速率限制
   - 审计日志记录

4. **API端点** (`backend/main.py`)
   - `/api/cve/verify` - 验证CVE
   - `/api/cve/{cve_id}/exploit` - 获取exploit代码
   - `/api/cve/list` - 列出CVE
   - `/api/cve/audit-logs` - 审计日志

### 前端组件

1. **Webshell界面** (`src/web/public/webshell.js`)
   - 终端风格UI
   - 实时结果展示
   - 历史记录管理

2. **CVE验证功能** (`src/web/public/app.js`)
   - CVE验证按钮
   - 结果展示
   - 错误处理

3. **样式** (`src/web/public/style.css`)
   - 终端风格样式
   - 响应式设计
   - 动画效果

## 🚀 后续改进

### 计划功能

1. **更多CVE支持**
   - 添加更多常见CVE
   - 支持自定义CVE

2. **增强验证**
   - 多命令交叉验证
   - 自动可信度评估

3. **Exploit生成**
   - 支持更多语言
   - 自定义payload

4. **批量验证**
   - 一键验证所有CVE
   - 并发执行

5. **报告导出**
   - PDF报告
   - HTML报告
   - JSON数据

## 📞 支持

如有问题或建议，请查看：
- 需求文档: `.kiro/specs/cve-harmless-verification/requirements.md`
- 设计文档: `.kiro/specs/cve-harmless-verification/design.md`

## 🎉 总结

CVE无害化验证功能让漏洞验证变得更加安全和直观！

**核心优势**:
- ✅ 无害命令，不破坏系统
- ✅ Webshell风格，直观展示
- ✅ 多种CVE支持
- ✅ 完整的安全防护
- ✅ 详细的审计日志

现在你可以：
1. 刷新浏览器
2. 扫描目标网站
3. 点击CVE漏洞
4. 点击"执行 whoami"等按钮
5. 查看webshell风格的执行结果！

**享受安全测试的乐趣吧！** 🎊
