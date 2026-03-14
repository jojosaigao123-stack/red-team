# Red Team Enhancement - 设计文档

## Overview

本设计文档描述如何将漏洞扫描器从"检测工具"升级为"真正的红队武器"。核心思路是：**检测 → 生成Exploit → 验证 → 确认**。

### 设计目标

1. **高覆盖率**: 为80%+的CVE提供可用exploit
2. **低误报率**: 通过自动验证将误报率降至5%以下
3. **高成功率**: 在真实靶场上成功率>90%
4. **快速响应**: 单个exploit验证<5秒
5. **易扩展**: 支持快速添加新CVE和exploit

### 设计原则

- **无害化**: 所有exploit只使用无害命令（whoami, pwd等）
- **可验证**: 每个exploit都有明确的验证方法
- **模块化**: Exploit生成、发送、验证完全解耦
- **智能化**: 自动选择最佳攻击向量和绕过技术
- **实战化**: 在真实靶场验证有效性

## Architecture

### 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                     Scanner Core                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ CVE Detector │→ │Exploit Engine│→ │  Validator   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   Exploit Generation Layer                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │RCE Generator │  │SQLi Generator│  │XXE Generator │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │SSRF Generator│  │Upload Gen.   │  │Deser. Gen.   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   Payload Delivery Layer                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │HTTP Sender   │  │Encoder       │  │WAF Bypass    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   Verification Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │Response Check│  │Callback Srv  │  │Pattern Match │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      Reporting Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │Report Gen.   │  │Attack Chain  │  │Export        │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### 核心组件

1. **Exploit Engine**: 根据CVE类型生成exploit
2. **Payload Generator**: 生成各种类型的payload
3. **Encoder**: 编码和混淆payload
4. **WAF Bypass**: 智能绕过防护
5. **Callback Server**: 接收SSRF/XXE等回调
6. **Validator**: 验证exploit是否成功
7. **Attack Chain Builder**: 组合多个exploit
8. **Report Generator**: 生成详细报告

## Components and Interfaces

### 1. Exploit Engine

**职责**: 根据CVE信息生成对应的exploit

```python
class ExploitEngine:
    """Exploit生成引擎"""
    
    def generate_exploit(self, cve_id: str, target_info: Dict) -> List[Exploit]:
        """
        生成exploit列表
        
        Args:
            cve_id: CVE编号
            target_info: 目标信息（URL、技术栈、版本等）
            
        Returns:
            Exploit列表（按优先级排序）
        """
        pass
    
    def select_best_vector(self, exploits: List[Exploit], 
                          target_info: Dict) -> Exploit:
        """选择最佳攻击向量"""
        pass
```

### 2. Payload Generators

**职责**: 为不同类型的漏洞生成payload

```python
class RCEPayloadGenerator:
    """RCE Payload生成器"""
    
    def generate_java_rce(self, command: str, framework: str) -> str:
        """生成Java RCE payload（OGNL/SpEL/JNDI）"""
        pass
    
    def generate_php_rce(self, command: str) -> str:
        """生成PHP RCE payload"""
        pass
    
    def generate_python_rce(self, command: str) -> str:
        """生成Python RCE payload"""
        pass
    
    def generate_nodejs_rce(self, command: str) -> str:
        """生成Node.js RCE payload"""
        pass

class SQLiPayloadGenerator:
    """SQL注入Payload生成器"""
    
    def generate_union_injection(self, columns: int, db_type: str) -> List[str]:
        """生成UNION注入payload"""
        pass
    
    def generate_boolean_blind(self, db_type: str) -> List[str]:
        """生成布尔盲注payload"""
        pass
    
    def generate_time_blind(self, db_type: str) -> List[str]:
        """生成时间盲注payload"""
        pass
    
    def generate_error_based(self, db_type: str) -> List[str]:
        """生成报错注入payload"""
        pass

class XXEPayloadGenerator:
    """XXE Payload生成器"""
    
    def generate_file_read(self, file_path: str) -> str:
        """生成文件读取payload"""
        pass
    
    def generate_ssrf(self, target_url: str) -> str:
        """生成SSRF payload"""
        pass
    
    def generate_dtd_callback(self, callback_url: str) -> str:
        """生成DTD回调payload"""
        pass

class SSRFPayloadGenerator:
    """SSRF Payload生成器"""
    
    def generate_internal_scan(self, ip_range: str) -> List[str]:
        """生成内网扫描payload"""
        pass
    
    def generate_cloud_metadata(self, cloud_provider: str) -> str:
        """生成云元数据访问payload"""
        pass
    
    def generate_callback(self, callback_url: str) -> str:
        """生成回调payload"""
        pass

class DeserializationPayloadGenerator:
    """反序列化Payload生成器"""
    
    def generate_java_gadget(self, gadget_type: str, command: str) -> bytes:
        """生成Java反序列化gadget"""
        pass
    
    def generate_php_unserialize(self, command: str) -> str:
        """生成PHP反序列化payload"""
        pass
    
    def generate_python_pickle(self, command: str) -> bytes:
        """生成Python pickle payload"""
        pass
```

### 3. Encoder & WAF Bypass

**职责**: 编码payload并绕过WAF

```python
class PayloadEncoder:
    """Payload编码器"""
    
    def url_encode(self, payload: str, double: bool = False) -> str:
        """URL编码"""
        pass
    
    def base64_encode(self, payload: str) -> str:
        """Base64编码"""
        pass
    
    def hex_encode(self, payload: str) -> str:
        """十六进制编码"""
        pass
    
    def unicode_encode(self, payload: str) -> str:
        """Unicode编码"""
        pass
    
    def html_entity_encode(self, payload: str) -> str:
        """HTML实体编码"""
        pass

class WAFBypass:
    """WAF绕过引擎"""
    
    def detect_waf(self, url: str) -> Optional[str]:
        """检测WAF类型"""
        pass
    
    def bypass_sqli_waf(self, payload: str, waf_type: str) -> List[str]:
        """绕过SQL注入WAF"""
        # 注释符绕过、大小写混淆、内联注释等
        pass
    
    def bypass_xss_waf(self, payload: str, waf_type: str) -> List[str]:
        """绕过XSS WAF"""
        # 标签变形、事件处理器、编码绕过等
        pass
    
    def bypass_rce_waf(self, payload: str, waf_type: str) -> List[str]:
        """绕过RCE WAF"""
        # 变量拼接、通配符、换行符绕过等
        pass
```

### 4. Callback Server

**职责**: 接收SSRF、XXE、反序列化等漏洞的回调

```python
class CallbackServer:
    """回调服务器"""
    
    def __init__(self, host: str = '0.0.0.0', port: int = 8888):
        self.host = host
        self.port = port
        self.callbacks: Dict[str, CallbackRecord] = {}
    
    def start(self):
        """启动回调服务器"""
        # HTTP服务器
        # LDAP服务器（JNDI注入）
        # DNS服务器（DNS外带）
        pass
    
    def generate_unique_url(self, cve_id: str, target: str) -> str:
        """生成唯一的回调URL"""
        # 格式: http://callback.server/{uuid}
        pass
    
    def check_callback(self, callback_id: str, timeout: int = 10) -> bool:
        """检查是否收到回调"""
        pass
    
    def get_callback_data(self, callback_id: str) -> Optional[Dict]:
        """获取回调数据"""
        pass

@dataclass
class CallbackRecord:
    """回调记录"""
    callback_id: str
    cve_id: str
    target_url: str
    timestamp: datetime
    received: bool
    data: Optional[Dict]
```

### 5. Validator

**职责**: 验证exploit是否成功执行

```python
class ExploitValidator:
    """Exploit验证器"""
    
    def validate_rce(self, response: str, expected_output: str) -> bool:
        """验证RCE是否成功"""
        # 检查响应中是否包含预期输出
        pass
    
    def validate_sqli(self, response: str, injection_type: str) -> bool:
        """验证SQL注入是否成功"""
        # UNION注入：检查数据
        # 布尔盲注：检查响应差异
        # 时间盲注：检查响应时间
        pass
    
    def validate_xxe(self, response: str, file_content: str) -> bool:
        """验证XXE是否成功"""
        # 检查文件内容是否泄露
        pass
    
    def validate_ssrf(self, callback_id: str, timeout: int = 10) -> bool:
        """验证SSRF是否成功"""
        # 检查回调服务器是否收到请求
        pass
    
    def validate_file_upload(self, upload_url: str, 
                            access_url: str) -> bool:
        """验证文件上传是否成功"""
        # 尝试访问上传的文件
        pass
    
    def validate_deserialization(self, callback_id: str, 
                                 timeout: int = 10) -> bool:
        """验证反序列化是否成功"""
        # 检查回调或响应
        pass
```

### 6. Attack Chain Builder

**职责**: 组合多个exploit形成攻击链

```python
class AttackChainBuilder:
    """攻击链构建器"""
    
    def build_chain(self, vulnerabilities: List[Vulnerability]) -> AttackChain:
        """构建攻击链"""
        # 1. 信息泄露 → 获取凭证
        # 2. SSRF → 访问内网服务
        # 3. SQL注入 → 写入webshell
        # 4. 文件上传 → 获取shell
        pass
    
    def execute_chain(self, chain: AttackChain) -> ChainResult:
        """执行攻击链"""
        pass

@dataclass
class AttackChain:
    """攻击链"""
    steps: List[AttackStep]
    description: str
    
@dataclass
class AttackStep:
    """攻击步骤"""
    vulnerability: Vulnerability
    exploit: Exploit
    expected_result: str
    next_steps: List[str]
```

### 7. Report Generator

**职责**: 生成详细的exploit报告

```python
class ReportGenerator:
    """报告生成器"""
    
    def generate_exploit_report(self, result: ExploitResult) -> Report:
        """生成exploit报告"""
        # 包含：
        # - 漏洞信息（CVE、严重程度、描述）
        # - Exploit详情（payload、HTTP请求）
        # - 验证结果（响应、截图）
        # - 危害分析
        # - 修复建议
        pass
    
    def generate_attack_chain_report(self, chain_result: ChainResult) -> Report:
        """生成攻击链报告"""
        # 包含攻击时间线和路径图
        pass
    
    def export_pdf(self, report: Report, output_path: str):
        """导出PDF报告"""
        pass
    
    def export_html(self, report: Report, output_path: str):
        """导出HTML报告"""
        pass
    
    def export_markdown(self, report: Report, output_path: str):
        """导出Markdown报告"""
        pass
```

## Data Models

### Exploit模型

```python
@dataclass
class Exploit:
    """Exploit模型"""
    cve_id: str
    name: str
    type: str  # rce, sqli, xxe, ssrf, deserialization, file_upload
    severity: str  # critical, high, medium, low
    target_framework: str
    payload_template: str
    verification_method: str
    priority: int  # 优先级（1-10）
    success_rate: float  # 历史成功率
    
    # Payload生成参数
    command: Optional[str] = None
    callback_url: Optional[str] = None
    file_path: Optional[str] = None
    
    # 验证参数
    expected_output: Optional[str] = None
    response_pattern: Optional[str] = None
    timeout: int = 10
    
    # 元数据
    description: str = ""
    references: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)

@dataclass
class ExploitResult:
    """Exploit执行结果"""
    exploit: Exploit
    target_url: str
    success: bool
    verified: bool
    
    # 请求信息
    request_method: str
    request_headers: Dict
    request_body: str
    
    # 响应信息
    response_status: int
    response_headers: Dict
    response_body: str
    response_time: float
    
    # 验证信息
    verification_output: str
    callback_received: bool
    callback_data: Optional[Dict]
    
    # 时间戳
    timestamp: datetime
    
    # 错误信息
    error: Optional[str] = None
```

### Vulnerability模型增强

```python
@dataclass
class Vulnerability:
    """漏洞模型（增强版）"""
    # 基本信息
    type: str
    severity: str
    location: str
    description: str
    
    # CVE信息
    cve_id: Optional[str] = None
    cvss_score: Optional[float] = None
    
    # Exploit信息
    exploits: List[Exploit] = field(default_factory=list)
    best_exploit: Optional[Exploit] = None
    
    # 验证信息
    confirmed: bool = False
    verification_result: Optional[ExploitResult] = None
    
    # 修复信息
    remediation: str = ""
    references: List[str] = field(default_factory=list)
    
    # 元数据
    discovered_at: datetime = field(default_factory=datetime.now)
    verified_at: Optional[datetime] = None
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Exploit生成完整性

*For any* CVE in the database, if an exploit template exists, then the exploit engine should generate at least one valid exploit payload
**Validates: Requirements 1.1**

### Property 2: Payload验证一致性

*For any* exploit execution, if the expected output appears in the response, then the validator should mark it as verified
**Validates: Requirements 2.1, 2.2**

### Property 3: 回调服务器可靠性

*For any* callback request, if it is sent to the callback server, then the server should record it within the timeout period
**Validates: Requirements 4.2, 4.6**

### Property 4: WAF绕过有效性

*For any* payload that is blocked by WAF, the bypass engine should generate at least 3 alternative payloads
**Validates: Requirements 7.1, 7.2**

### Property 5: 攻击链逻辑性

*For any* attack chain, each step's output should satisfy the next step's input requirements
**Validates: Requirements 6.1, 6.7**

### Property 6: 报告完整性

*For any* verified exploit, the report should contain the complete HTTP request, response, and verification evidence
**Validates: Requirements 9.2, 9.3**

### Property 7: 无害命令约束

*For all* RCE exploits, the command should be in the harmless command whitelist (whoami, pwd, hostname, id, echo)
**Validates: Requirements 1.2**

### Property 8: 超时保护

*For any* exploit execution, if it exceeds the timeout period, the system should terminate it and mark as "timeout"
**Validates: Technical Constraints**

### Property 9: 编码可逆性

*For any* payload encoding, decoding the encoded payload should produce the original payload
**Validates: Requirements 7.1**

### Property 10: CVE覆盖率

*For any* CVE database update, the exploit coverage rate should not decrease
**Validates: Requirements 10.1, 10.3**

## Error Handling

### 1. Exploit生成失败

```python
try:
    exploit = exploit_engine.generate_exploit(cve_id, target_info)
except ExploitGenerationError as e:
    logger.error(f"Failed to generate exploit for {cve_id}: {e}")
    # 降级：使用通用exploit模板
    exploit = get_generic_exploit(cve_type)
```

### 2. Payload发送失败

```python
try:
    response = send_payload(exploit, target_url)
except (ConnectionError, Timeout) as e:
    logger.warning(f"Failed to send payload: {e}")
    # 重试3次，使用指数退避
    for attempt in range(3):
        time.sleep(2 ** attempt)
        try:
            response = send_payload(exploit, target_url)
            break
        except:
            continue
    else:
        # 标记为"无法验证"
        return ExploitResult(success=False, error="Connection failed")
```

### 3. 验证超时

```python
try:
    verified = validator.validate_exploit(exploit, response, timeout=10)
except ValidationTimeout:
    logger.warning(f"Validation timeout for {exploit.cve_id}")
    # 标记为"可能存在但无法确认"
    return ExploitResult(success=True, verified=False, 
                        error="Validation timeout")
```

### 4. 回调服务器故障

```python
try:
    callback_server.start()
except PortInUseError:
    logger.error("Callback server port already in use")
    # 尝试使用备用端口
    callback_server.port = find_available_port()
    callback_server.start()
```

### 5. WAF检测

```python
if waf_detected(response):
    logger.info(f"WAF detected: {waf_type}")
    # 自动尝试绕过
    bypass_payloads = waf_bypass.generate_bypass(payload, waf_type)
    for bypass_payload in bypass_payloads:
        response = send_payload(bypass_payload, target_url)
        if not waf_detected(response):
            logger.info("WAF bypass successful")
            break
```

## Testing Strategy

### Unit Tests

**核心功能单元测试**:

1. **Payload生成测试**
   - 测试各种类型的payload生成
   - 验证payload格式正确性
   - 测试边界条件

2. **编码器测试**
   - 测试各种编码方式
   - 验证编码可逆性
   - 测试特殊字符处理

3. **验证器测试**
   - 测试各种验证方法
   - 模拟成功和失败场景
   - 测试超时处理

### Property-Based Tests

**通用属性测试**:

1. **Property Test: Exploit生成完整性**
   ```python
   @given(cve_id=st.sampled_from(CVE_DATABASE.keys()))
   def test_exploit_generation_completeness(cve_id):
       """测试exploit生成完整性"""
       exploits = exploit_engine.generate_exploit(cve_id, {})
       assert len(exploits) > 0, f"No exploit generated for {cve_id}"
       assert all(e.payload_template for e in exploits)
   ```

2. **Property Test: 编码可逆性**
   ```python
   @given(payload=st.text(min_size=1))
   def test_encoding_reversibility(payload):
       """测试编码可逆性"""
       encoded = encoder.url_encode(payload)
       decoded = urllib.parse.unquote(encoded)
       assert decoded == payload
   ```

3. **Property Test: 无害命令约束**
   ```python
   @given(exploit=st.builds(Exploit, type=st.just('rce')))
   def test_harmless_command_constraint(exploit):
       """测试无害命令约束"""
       if exploit.command:
           assert exploit.command in HARMLESS_COMMANDS
   ```

### Integration Tests

**集成测试**:

1. **真实靶场测试**
   - testphp.vulnweb.com (SQL注入)
   - vulfocus/struts2-066 (Struts2 RCE)
   - vulhub/log4j (Log4j RCE)
   - vulhub/spring4shell (Spring RCE)

2. **回调服务器测试**
   - 启动回调服务器
   - 发送SSRF payload
   - 验证回调接收

3. **攻击链测试**
   - 构建多步攻击链
   - 验证每步执行
   - 验证最终结果

### Performance Tests

**性能测试**:

1. **Exploit生成性能**
   - 目标: < 100ms per exploit
   - 测试100个CVE的生成时间

2. **Payload发送性能**
   - 目标: < 5s per exploit
   - 测试并发发送

3. **验证性能**
   - 目标: < 2s per validation
   - 测试各种验证方法

## Implementation Plan

### Phase 1: 基础设施 (Week 1-2)

1. **Callback Server**
   - HTTP服务器
   - LDAP服务器（JNDI）
   - DNS服务器

2. **Exploit Engine核心**
   - Exploit模型
   - 基础生成逻辑
   - 优先级排序

3. **Validator核心**
   - 响应检查
   - Pattern匹配
   - 超时处理

### Phase 2: Payload Generators (Week 3-4)

1. **RCE Payload Generator**
   - Java (OGNL/SpEL/JNDI)
   - PHP
   - Python
   - Node.js

2. **SQLi Payload Generator**
   - UNION注入
   - 布尔盲注
   - 时间盲注
   - 报错注入

3. **XXE/SSRF Payload Generator**
   - 文件读取
   - SSRF
   - DTD回调

### Phase 3: 高危CVE Exploit (Week 5-6)

1. **Struts2系列**
   - S2-045 (CVE-2017-5638)
   - S2-057 (CVE-2018-11776)
   - S2-066 (CVE-2023-50164)

2. **Spring系列**
   - Spring4Shell (CVE-2022-22965)
   - Spring Cloud Gateway (CVE-2022-22947)

3. **国产OA系列**
   - 用友NC RCE
   - 泛微OA RCE
   - 致远OA文件上传

### Phase 4: WAF Bypass & 攻击链 (Week 7-8)

1. **WAF Bypass**
   - WAF检测
   - SQL注入绕过
   - XSS绕过
   - RCE绕过

2. **Attack Chain Builder**
   - 攻击链构建
   - 攻击链执行
   - 结果验证

### Phase 5: 报告 & 测试 (Week 9-10)

1. **Report Generator**
   - 详细报告生成
   - PDF/HTML/Markdown导出
   - 攻击路径图

2. **真实靶场测试**
   - 所有exploit在靶场验证
   - 成功率统计
   - 性能优化

## Security Considerations

1. **无害化原则**: 所有exploit只使用无害命令
2. **日志记录**: 记录所有攻击尝试
3. **权限控制**: 限制callback服务器权限
4. **合规性**: 遵守网络安全法
5. **目标保护**: 不对目标系统造成破坏

## Performance Optimization

1. **并发执行**: 使用asyncio并发发送payload
2. **缓存机制**: 缓存exploit生成结果
3. **连接池**: 复用HTTP连接
4. **超时控制**: 合理设置超时时间
5. **资源限制**: 限制并发数和内存使用

## Deployment

1. **依赖安装**: pip install -r requirements.txt
2. **配置文件**: config/exploit_config.yaml
3. **启动服务**: python main.py --enable-callback-server
4. **Docker部署**: docker-compose up -d

## Monitoring & Metrics

1. **Exploit覆盖率**: 监控CVE覆盖情况
2. **验证成功率**: 统计验证成功率
3. **响应时间**: 监控exploit执行时间
4. **错误率**: 统计各类错误
5. **回调统计**: 统计回调接收情况

## Future Enhancements

1. **机器学习**: 使用ML优化攻击向量选择
2. **0day挖掘**: 集成模糊测试
3. **横向移动**: 支持内网渗透
4. **持久化**: 支持后门植入（仅测试环境）
5. **自动化报告**: AI生成渗透测试报告
