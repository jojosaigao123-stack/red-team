# HTB主机渗透测试系统 - 设计文档

## 概述

HTB主机渗透测试系统是一个专业的自动化渗透测试工具，专为HackTheBox等CTF平台设计。系统采用模块化架构，支持从IP地址开始的完整渗透测试流程，包括信息收集、漏洞扫描、漏洞利用和报告生成。

## 架构设计

### 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 UI Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  扫描配置面板  │  │  实时进度显示  │  │  结果展示面板  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  扫描API      │  │  WebSocket   │  │  报告API      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    扫描引擎 Core Layer                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Host Scanner Orchestrator                   │   │
│  │  (扫描流程编排、任务调度、结果聚合)                      │   │
│  └──────────────────────────────────────────────────────┘   │
│                              │                               │
│  ┌───────────┬───────────┬───────────┬───────────┬────────┐ │
│  │           │           │           │           │        │ │
│  ▼           ▼           ▼           ▼           ▼        ▼ │
│ ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐    │
│ │Port │  │Serv │  │ OS  │  │ CVE │  │ Web │  │Expl │    │
│ │Scan │  │Detect│  │Detect│  │Scan │  │Scan │  │oit │    │
│ └─────┘  └─────┘  └─────┘  └─────┘  └─────┘  └─────┘    │
│                                                             │
│ ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐             │
│ │Sub  │  │Dir  │  │Weak │  │Smart│  │Report│             │
│ │domain│  │Brute│  │Pass │  │Strat│  │Gen  │             │
│ └─────┘  └─────┘  └─────┘  └─────┘  └─────┘             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    工具集成 Tool Layer                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  nmap    │  │ masscan  │  │ gobuster │  │  hydra   │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │sublist3r │  │  amass   │  │metasploit│  │  custom  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 扫描流程

```
开始扫描
    │
    ▼
┌─────────────────┐
│ 1. 目标解析      │  识别IP/域名/CIDR
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ 2. 主机发现      │  Ping扫描，确认主机在线
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ 3. 端口扫描      │  快速/标准/完整扫描
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ 4. 服务识别      │  版本检测、指纹识别
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ 5. OS检测        │  操作系统指纹识别
└─────────────────┘
    │
    ├──────────────────┬──────────────────┬──────────────────┐
    │                  │                  │                  │
    ▼                  ▼                  ▼                  ▼
┌─────────┐      ┌─────────┐      ┌─────────┐      ┌─────────┐
│6a.CVE扫描│      │6b.Web扫描│      │6c.子域名 │      │6d.目录  │
│         │      │         │      │   枚举   │      │   爆破  │
└─────────┘      └─────────┘      └─────────┘      └─────────┘
    │                  │                  │                  │
    └──────────────────┴──────────────────┴──────────────────┘
                              │
                              ▼
                      ┌─────────────────┐
                      │ 7. 弱密码测试    │
                      └─────────────────┘
                              │
                              ▼
                      ┌─────────────────┐
                      │ 8. 漏洞利用      │  (可选)
                      └─────────────────┘
                              │
                              ▼
                      ┌─────────────────┐
                      │ 9. 报告生成      │
                      └─────────────────┘
                              │
                              ▼
                          扫描完成
```

## 组件和接口

### 1. Host Scanner Orchestrator (扫描编排器)

**职责:**
- 解析目标输入（IP/域名/CIDR）
- 编排扫描流程
- 管理扫描任务队列
- 聚合扫描结果
- 发送实时进度更新

**接口:**
```python
class HostScannerOrchestrator:
    async def scan_host(self, target: str, config: ScanConfig) -> ScanResult
    async def scan_multiple_hosts(self, targets: List[str], config: ScanConfig) -> List[ScanResult]
    async def get_scan_progress(self, scan_id: str) -> ScanProgress
    async def stop_scan(self, scan_id: str) -> bool
```

### 2. Port Scanner Module (端口扫描模块)

**职责:**
- 执行TCP/UDP端口扫描
- 支持多种扫描模式（SYN/Connect/UDP）
- 实现扫描速率控制
- 检测端口状态（open/closed/filtered）

**接口:**
```python
class PortScanner:
    async def scan_ports(self, target: str, ports: str, scan_type: str) -> List[OpenPort]
    async def quick_scan(self, target: str) -> List[OpenPort]  # TOP 100
    async def standard_scan(self, target: str) -> List[OpenPort]  # TOP 1000
    async def full_scan(self, target: str) -> List[OpenPort]  # 1-65535
```

### 3. Service Detection Module (服务检测模块)

**职责:**
- 识别服务类型和版本
- 提取服务banner
- 检测SSL/TLS配置
- 识别Web服务器类型

**接口:**
```python
class ServiceDetector:
    async def detect_service(self, target: str, port: int) -> ServiceInfo
    async def detect_all_services(self, target: str, ports: List[int]) -> List[ServiceInfo]
    async def get_banner(self, target: str, port: int) -> str
```

### 4. OS Detection Module (操作系统检测模块)

**职责:**
- TCP/IP指纹识别
- TTL值分析
- 服务组合分析
- 操作系统版本推断

**接口:**
```python
class OSDetector:
    async def detect_os(self, target: str, open_ports: List[OpenPort]) -> OSInfo
    def analyze_ttl(self, ttl: int) -> str
    def analyze_services(self, services: List[ServiceInfo]) -> str
```

### 5. CVE Scanner Module (CVE扫描模块)

**职责:**
- 查询CVE数据库
- 匹配服务版本与CVE
- 评估漏洞严重程度
- 查找公开exploit

**接口:**
```python
class CVEScanner:
    async def scan_cves(self, service: ServiceInfo) -> List[CVEInfo]
    async def search_exploits(self, cve_id: str) -> List[ExploitInfo]
    def calculate_risk_score(self, cves: List[CVEInfo]) -> float
```

### 6. Web Scanner Module (Web扫描模块)

**职责:**
- 集成现有Web扫描器
- 自动扫描HTTP/HTTPS端口
- 检测Web应用漏洞
- 生成Web扫描报告

**接口:**
```python
class WebScanner:
    async def scan_web_service(self, url: str, config: WebScanConfig) -> WebScanResult
    async def scan_all_web_ports(self, target: str, web_ports: List[int]) -> List[WebScanResult]
```

### 7. Subdomain Enumerator (子域名枚举器)

**职责:**
- DNS查询和爆破
- 使用多个数据源
- 验证子域名可达性
- 解析子域名IP

**接口:**
```python
class SubdomainEnumerator:
    async def enumerate_subdomains(self, domain: str) -> List[Subdomain]
    async def verify_subdomain(self, subdomain: str) -> bool
    async def resolve_subdomain(self, subdomain: str) -> str
```

### 8. Directory Bruteforcer (目录爆破器)

**职责:**
- 使用字典爆破目录
- 递归扫描子目录
- 识别敏感文件
- 检测目录权限

**接口:**
```python
class DirectoryBruteforcer:
    async def bruteforce_directories(self, url: str, wordlist: str) -> List[Directory]
    async def scan_recursive(self, url: str, max_depth: int) -> List[Directory]
    def is_sensitive_file(self, filename: str) -> bool
```

### 9. Credential Tester (凭证测试器)

**职责:**
- 测试常见弱密码
- 支持多种协议（SSH/FTP/MySQL等）
- 实现速率限制
- 避免账户锁定

**接口:**
```python
class CredentialTester:
    async def test_credentials(self, target: str, port: int, service: str) -> List[Credential]
    async def test_ssh(self, target: str, port: int) -> Optional[Credential]
    async def test_ftp(self, target: str, port: int) -> Optional[Credential]
```

### 10. Exploit Module (漏洞利用模块)

**职责:**
- 管理exploit库
- 执行自动化利用
- 建立反向shell
- 记录利用结果

**接口:**
```python
class ExploitModule:
    async def execute_exploit(self, target: str, exploit: ExploitInfo) -> ExploitResult
    async def get_available_exploits(self, cve_id: str) -> List[ExploitInfo]
    async def establish_shell(self, target: str, port: int) -> Shell
```

### 11. Smart Strategy Module (智能策略模块)

**职责:**
- 检测WAF/IDS/IPS
- 自动调整扫描策略
- 实现WAF绕过技术
- 优化扫描参数

**接口:**
```python
class SmartStrategy:
    async def detect_waf(self, target: str) -> Optional[str]
    async def adjust_scan_strategy(self, target: str, detection: str) -> ScanConfig
    def get_bypass_techniques(self, waf_type: str) -> List[str]
```

### 12. Report Generator (报告生成器)

**职责:**
- 生成渗透测试报告
- 支持多种格式（PDF/HTML/MD）
- 包含漏洞详情和修复建议
- 生成攻击路径图

**接口:**
```python
class ReportGenerator:
    async def generate_report(self, scan_result: ScanResult, format: str) -> bytes
    def create_executive_summary(self, scan_result: ScanResult) -> str
    def create_vulnerability_details(self, vulnerabilities: List[Vulnerability]) -> str
    def create_attack_path_diagram(self, scan_result: ScanResult) -> str
```

## 数据模型

### ScanConfig (扫描配置)
```python
@dataclass
class ScanConfig:
    scan_mode: str  # 'quick', 'standard', 'full', 'stealth', 'htb'
    port_range: str  # '1-1000', '1-65535', 'top100'
    enable_service_detection: bool
    enable_os_detection: bool
    enable_cve_scan: bool
    enable_web_scan: bool
    enable_subdomain_enum: bool
    enable_directory_brute: bool
    enable_credential_test: bool
    enable_exploit: bool
    scan_rate: int  # packets per second
    timeout: int  # seconds
    max_retries: int
```

### OpenPort (开放端口)
```python
@dataclass
class OpenPort:
    port: int
    protocol: str  # 'tcp', 'udp'
    state: str  # 'open', 'closed', 'filtered'
    service: Optional[str]
```

### ServiceInfo (服务信息)
```python
@dataclass
class ServiceInfo:
    port: int
    service_name: str
    version: str
    banner: str
    ssl_enabled: bool
    ssl_version: Optional[str]
    cpe: Optional[str]  # Common Platform Enumeration
```

### OSInfo (操作系统信息)
```python
@dataclass
class OSInfo:
    os_family: str  # 'Windows', 'Linux', 'Unix'
    os_name: str  # 'Ubuntu 20.04', 'Windows 10'
    os_version: str
    confidence: float  # 0-100
    ttl: int
    fingerprint: str
```

### CVEInfo (CVE信息)
```python
@dataclass
class CVEInfo:
    cve_id: str
    cvss_score: float
    severity: str  # 'critical', 'high', 'medium', 'low'
    description: str
    published_date: str
    affected_versions: List[str]
    exploits_available: bool
    exploit_links: List[str]
```

### ScanResult (扫描结果)
```python
@dataclass
class ScanResult:
    scan_id: str
    target: str
    start_time: datetime
    end_time: datetime
    duration: float
    status: str  # 'running', 'completed', 'failed'
    
    # 扫描结果
    host_status: str  # 'up', 'down'
    open_ports: List[OpenPort]
    services: List[ServiceInfo]
    os_info: Optional[OSInfo]
    cves: List[CVEInfo]
    web_vulnerabilities: List[Vulnerability]
    subdomains: List[Subdomain]
    directories: List[Directory]
    credentials: List[Credential]
    exploits_executed: List[ExploitResult]
    
    # 统计信息
    total_ports_scanned: int
    total_vulnerabilities: int
    critical_vulnerabilities: int
    high_vulnerabilities: int
    risk_score: float
```

## 错误处理

### 错误类型

1. **网络错误**
   - 目标不可达
   - 连接超时
   - 连接被拒绝

2. **扫描错误**
   - 端口扫描失败
   - 服务识别失败
   - WAF/IDS阻断

3. **工具错误**
   - nmap未安装
   - 工具执行失败
   - 权限不足

4. **配置错误**
   - 无效的IP地址
   - 无效的端口范围
   - 无效的扫描模式

### 错误处理策略

```python
class ErrorHandler:
    def handle_network_error(self, error: NetworkError) -> None:
        # 记录错误，标记主机为down，继续扫描其他目标
        pass
    
    def handle_scan_error(self, error: ScanError) -> None:
        # 尝试降级扫描策略，如果失败则跳过该模块
        pass
    
    def handle_tool_error(self, error: ToolError) -> None:
        # 尝试使用备用工具，如果无备用则报告错误
        pass
    
    def handle_config_error(self, error: ConfigError) -> None:
        # 返回错误信息给用户，要求修正配置
        pass
```

## 测试策略

### 单元测试

- 测试每个模块的核心功能
- 使用mock对象模拟外部工具
- 测试错误处理逻辑
- 测试边界条件

### 集成测试

- 测试模块间的交互
- 测试完整扫描流程
- 使用测试靶机（DVWA/Metasploitable）
- 验证扫描结果准确性

### 性能测试

- 测试扫描速度
- 测试并发扫描能力
- 测试内存和CPU占用
- 测试大规模目标扫描

### 安全测试

- 测试权限控制
- 测试数据加密
- 测试日志记录
- 测试速率限制

## 部署架构

### 开发环境
```
本地开发 → Git → GitHub
```

### 生产环境
```
用户浏览器 → Nginx → FastAPI → 扫描引擎 → 外部工具
                                    ↓
                                 数据库
```

### 依赖项
- Python 3.8+
- nmap 7.80+
- masscan 1.0+
- gobuster 3.0+
- hydra 9.0+
- sublist3r
- playwright (现有)
- aiohttp (现有)

## 性能优化

### 1. 并发扫描
- 使用asyncio实现异步扫描
- 端口扫描并发数: 100
- 服务检测并发数: 10
- Web扫描并发数: 5

### 2. 缓存策略
- 缓存DNS查询结果
- 缓存CVE数据库查询
- 缓存服务指纹数据

### 3. 扫描优化
- 优先扫描常用端口
- 跳过已知关闭的端口
- 使用SYN扫描提高速度
- 实现智能超时机制

## 安全考虑

### 1. 授权验证
- 仅允许扫描授权目标
- 记录所有扫描活动
- 实现IP白名单

### 2. 速率限制
- 限制扫描速率避免DoS
- 实现自适应速率控制
- 检测并响应阻断

### 3. 数据保护
- 加密存储敏感数据
- 安全传输扫描结果
- 定期清理历史数据

### 4. 日志审计
- 记录所有扫描操作
- 记录漏洞利用尝试
- 记录系统错误和异常

## 扩展性设计

### 1. 插件系统
- 支持自定义扫描模块
- 支持自定义exploit
- 支持自定义报告模板

### 2. API接口
- RESTful API
- WebSocket实时通信
- GraphQL查询接口

### 3. 集成能力
- 集成Metasploit
- 集成Burp Suite
- 集成SIEM系统

## 监控和日志

### 1. 性能监控
- 扫描速度监控
- 资源使用监控
- 错误率监控

### 2. 日志级别
- DEBUG: 详细调试信息
- INFO: 一般信息
- WARNING: 警告信息
- ERROR: 错误信息
- CRITICAL: 严重错误

### 3. 日志格式
```
[时间] [级别] [模块] [扫描ID] 消息
```

## 用户界面设计

### 1. 扫描配置面板
- 目标输入框（支持IP/域名/CIDR）
- 扫描模式选择（快速/标准/深度/隐蔽/HTB）
- 高级选项（端口范围、超时、并发数）
- 功能模块开关（CVE/Web/子域名/目录/弱密码/Exploit）

### 2. 实时进度显示
- 当前扫描阶段
- 进度百分比
- 已发现端口/服务/漏洞数量
- 预计剩余时间
- 实时日志流

### 3. 结果展示面板
- 主机信息卡片（IP/OS/状态）
- 端口列表（端口/服务/版本）
- 漏洞列表（CVE/严重程度/描述）
- Web漏洞列表
- 发现的凭证
- 攻击路径图

### 4. 报告导出
- PDF格式
- HTML格式
- Markdown格式
- JSON格式（API）

## 实现优先级

### Phase 1: 核心功能（1周）
1. Host Scanner Orchestrator
2. Port Scanner Module
3. Service Detection Module
4. 基础UI（目标输入、进度显示、结果展示）

### Phase 2: 漏洞扫描（1周）
1. OS Detection Module
2. CVE Scanner Module
3. Web Scanner Integration
4. 漏洞详情展示

### Phase 3: 高级功能（1周）
1. Subdomain Enumerator
2. Directory Bruteforcer
3. Credential Tester
4. 报告生成器

### Phase 4: 专业功能（1周）
1. Exploit Module
2. Smart Strategy Module
3. 多目标并行扫描
4. 完整报告系统

## 总结

HTB主机渗透测试系统采用模块化设计，每个模块职责清晰，接口明确。系统支持从IP地址开始的完整渗透测试流程，包括端口扫描、服务识别、漏洞检测、漏洞利用和报告生成。通过智能策略模块，系统能够自动适应不同的目标环境，提高扫描成功率。系统设计考虑了性能、安全性和可扩展性，能够满足专业渗透测试人员的需求。
