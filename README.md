# Web Vulnerability Scanner (Web漏洞扫描器)

基于 LLM (大语言模型) 的智能 Web 漏洞扫描工具，使用 Qwen (通义千问) 进行智能分析。

## 功能特性

### 🕷️ 智能爬虫
- **Playwright 浏览器引擎**: 支持 JavaScript 渲染的动态页面
- **深度爬取**: 可配置爬取深度和最大页面数
- **robots.txt 解析**: 自动识别和遵守网站爬虫规则
- **链接提取**: 自动发现页面中的链接、表单、输入点

### 🔬 LLM 智能分析
- **页面结构分析**: 识别导航元素、输入点、动态区域
- **漏洞模式识别**: 基于 AI 识别潜在安全问题
- **风险评估**: 自动评估整体安全风险等级

### 🛡️ 漏洞检测
- **XSS (跨站脚本)**: 反射型、存储型 XSS 检测
- **SQL 注入**: 基于错误、布尔盲注、时间盲注检测
- **路径遍历**: 目录穿越漏洞检测
- **安全头检查**: CSP、X-Frame-Options、HSTS 等

### 🔍 漏洞验证
- **自动化验证**: 使用 payload 自动验证潜在漏洞
- **误报过滤**: 减少误报，提高准确性
- **证据收集**: 记录验证过程和证据

### 📊 报告生成
- **JSON 格式报告**: 结构化的扫描结果
- **漏洞分类**: 按严重程度和类型分类
- **修复建议**: 提供漏洞修复建议

### 👁️ 视觉分析 (可选)
- **CAPTCHA 检测**: 识别验证码
- **截图分析**: 页面视觉分析

## 安装

```bash
# 克隆项目
git clone <repo-url>
cd web-vulnerability-scanner

# 安装依赖
npm install

# 安装 Playwright 浏览器
npx playwright install chromium
```

## 配置

### 方式一：使用 .env 文件 (推荐)

```bash
# 复制示例配置
cp .env.example .env

# 编辑 .env 文件，填入你的 API Key
```

**.env 配置项说明：**

```env
# LLM 配置 (必需)
QWEN_API_KEY=your_api_key      # 阿里云通义千问 API Key
LLM_PROVIDER=qwen              # 提供商: qwen | openai | local
LLM_MODEL=qwen-turbo           # 模型名称
LLM_MAX_TOKENS=4096            # 最大 token 数

# 爬虫配置
CRAWL_MAX_DEPTH=3              # 最大爬取深度
CRAWL_MAX_PAGES=100            # 最大页面数
CRAWL_TIMEOUT=300000           # 超时时间 (毫秒)
CRAWL_CONCURRENCY=5            # 并发数
CRAWL_RESPECT_ROBOTS=true      # 遵守 robots.txt
CRAWL_WAIT_DYNAMIC=true        # 等待动态内容

# 验证配置
VERIFY_XSS=true                # 启用 XSS 检测
VERIFY_SQLI=true               # 启用 SQL 注入检测
VERIFY_PATH_TRAVERSAL=true     # 启用路径遍历检测
VERIFY_MAX_PAYLOADS=10         # 每个注入点最大 payload 数

# 输出配置
OUTPUT_PATH=./scan-report.json # 报告输出路径
OUTPUT_SCREENSHOTS=false       # 是否包含截图

# 视觉配置 (可选)
VISION_ENABLED=false           # 启用视觉分析
VISION_MODEL=qwen-vl-plus      # 视觉模型
VISION_SOLVE_CAPTCHA=false     # 尝试解决验证码
```

### 方式二：命令行参数

```bash
# 设置环境变量
set QWEN_API_KEY=your_api_key

# 运行扫描
npx ts-node src/cli/index.ts https://target.com [options]
```

## 使用方法

### 方式一：Web 界面 (推荐) - Python 后端

```bash
# 1. 安装 Python 依赖
cd backend
pip install -r requirements.txt

# 2. 启动后端服务器
python start.py

# 3. 在浏览器打开 http://localhost:8000
```

Web 界面功能：
- ⚙️ 在页面配置 API Key（无需修改配置文件）
- 📝 可视化配置目标 URL 和扫描参数
- 🔄 实时显示爬取进度和发现的页面
- 📊 实时显示发现的漏洞
- 📜 详细的扫描日志
- 📋 扫描历史记录（SQLite 存储）
- 📈 扫描完成后的统计摘要

### 方式二：Node.js Web 界面

```bash
# 启动 Node.js Web 服务器
npm run web

# 在浏览器打开 http://localhost:3001
```

### 方式三：命令行

```bash
# 基本扫描
npx ts-node src/cli/index.ts https://example.com

# 指定输出文件
npx ts-node src/cli/index.ts https://example.com -o report.json

# 设置爬取深度
npx ts-node src/cli/index.ts https://example.com -d 5

# 详细输出模式
npx ts-node src/cli/index.ts https://example.com -v

# 完整示例
npx ts-node src/cli/index.ts https://example.com -o report.json -d 3 -v --max-pages 50
```

### 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--output` | `-o` | 输出文件路径 | `./scan-report.json` |
| `--depth` | `-d` | 最大爬取深度 | `3` |
| `--max-pages` | | 最大页面数 | `100` |
| `--timeout` | `-t` | 超时时间(秒) | `300` |
| `--concurrency` | `-c` | 并发数 | `5` |
| `--verbose` | `-v` | 详细输出 | `false` |
| `--llm-model` | | LLM 模型 | `qwen-turbo` |
| `--vision-model` | | 视觉模型 | - |
| `--help` | `-h` | 显示帮助 | - |

## 合法靶场网站

以下是一些可以合法测试的漏洞靶场：

### 在线靶场
1. **OWASP WebGoat** - https://owasp.org/www-project-webgoat/
2. **HackTheBox** - https://www.hackthebox.com/
3. **TryHackMe** - https://tryhackme.com/
4. **PortSwigger Web Security Academy** - https://portswigger.net/web-security

### 本地靶场 (推荐)
1. **DVWA (Damn Vulnerable Web Application)**
   ```bash
   docker run --rm -it -p 80:80 vulnerables/web-dvwa
   # 访问 http://localhost
   # 默认账号: admin/password
   ```

2. **OWASP Juice Shop**
   ```bash
   docker run --rm -p 3000:3000 bkimminich/juice-shop
   # 访问 http://localhost:3000
   ```

3. **bWAPP**
   ```bash
   docker run -d -p 80:80 raesene/bwapp
   # 访问 http://localhost/install.php
   ```

4. **Mutillidae II**
   ```bash
   docker run -d -p 80:80 citizenstig/nowasp
   # 访问 http://localhost/mutillidae
   ```

⚠️ **重要提示**: 只在你有权限测试的系统上使用此工具。未经授权的渗透测试是违法的。

## 运行测试

```bash
# 运行所有测试
npm test

# 运行测试并查看覆盖率
npm test -- --coverage
```

## 项目结构

```
├── backend/           # Python 后端
│   ├── main.py           # FastAPI 服务器
│   ├── database.py       # SQLite 数据库操作
│   ├── start.py          # 启动脚本
│   └── requirements.txt  # Python 依赖
├── src/
│   ├── cli/           # 命令行接口
│   ├── config/        # 配置管理
│   ├── core/          # 核心编排器
│   ├── crawler/       # 爬虫模块
│   │   ├── browser.ts    # Playwright 浏览器管理
│   │   ├── crawler.ts    # 爬虫逻辑
│   │   ├── extractor.ts  # HTML 元素提取
│   │   └── robots.ts     # robots.txt 解析
│   ├── headers/       # 安全头检查
│   ├── llm/           # LLM 集成
│   │   ├── client.ts     # Qwen API 客户端
│   │   └── analyzer.ts   # 页面/漏洞分析
│   ├── reporter/      # 报告生成
│   ├── utils/         # 工具函数
│   ├── verifier/      # 漏洞验证
│   │   ├── xss.ts        # XSS 验证
│   │   ├── sqli.ts       # SQL 注入验证
│   │   └── path-traversal.ts  # 路径遍历验证
│   ├── vision/        # 视觉分析 (可选)
│   └── web/           # Node.js Web 界面
│       ├── server.ts     # WebSocket 服务器
│       └── public/       # 前端静态文件
└── .env.example       # 环境变量模板
```

## 获取 Qwen API Key

1. 访问 [阿里云百炼平台](https://bailian.console.aliyun.com/)
2. 注册/登录账号
3. 创建 API Key
4. 将 API Key 填入 `.env` 文件

## License

MIT
