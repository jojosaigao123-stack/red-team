# Red Team Enhancement - 红队能力增强

## Introduction

作为红队，我们的目标是找到**真实可利用的漏洞**，而不是误报。当前系统有100+个CVE检测规则，但缺少真正可用的exploit和验证机制。本spec旨在将扫描器从"检测工具"升级为"真正的红队武器"。

## Glossary

- **Red Team (红队)**: 模拟攻击者的安全团队，目标是找到并利用真实漏洞
- **Exploit**: 可执行的漏洞利用代码，能够验证漏洞真实存在
- **Payload**: 注入到目标系统的恶意代码或命令
- **CVE**: Common Vulnerabilities and Exposures，通用漏洞披露
- **RCE**: Remote Code Execution，远程代码执行
- **PoC**: Proof of Concept，概念验证代码
- **Harmless Command**: 无害命令，用于验证但不破坏目标系统（如whoami, pwd）
- **Callback Server**: 回调服务器，用于接收SSRF、XXE等漏洞的验证请求

## Requirements

### Requirement 1: 真实Exploit生成引擎

**User Story:** 作为红队成员，我想要为每个检测到的CVE生成真实可用的exploit，这样我才能验证漏洞是否真的可以利用。

#### Acceptance Criteria

1. WHEN 检测到一个CVE THEN 系统 SHALL 自动生成对应的exploit payload
2. WHEN 生成exploit THEN 系统 SHALL 只使用无害命令（whoami, pwd, hostname等）
3. WHEN exploit包含命令执行 THEN 系统 SHALL 提供多种编码方式（base64, hex, unicode）
4. WHEN 目标是Java应用 THEN 系统 SHALL 生成OGNL/SpEL/JNDI注入payload
5. WHEN 目标是PHP应用 THEN 系统 SHALL 生成PHP代码执行payload
6. WHEN 目标是Python应用 THEN 系统 SHALL 生成Python代码执行payload
7. WHEN 目标是Node.js应用 THEN 系统 SHALL 生成JavaScript代码执行payload

### Requirement 2: 智能Payload验证系统

**User Story:** 作为红队成员，我想要自动验证exploit是否成功执行，这样我就知道漏洞是真实可利用的，而不是误报。

#### Acceptance Criteria

1. WHEN 发送exploit后 THEN 系统 SHALL 检查响应中是否包含预期的命令输出
2. WHEN 验证RCE漏洞 THEN 系统 SHALL 执行`echo [随机字符串]`并检查响应
3. WHEN 验证SQL注入 THEN 系统 SHALL 执行`SELECT [随机数字]`并检查响应
4. WHEN 验证XXE THEN 系统 SHALL 读取`/etc/hostname`并检查响应
5. WHEN 验证SSRF THEN 系统 SHALL 使用callback服务器接收请求
6. WHEN 验证文件上传 THEN 系统 SHALL 上传测试文件并尝试访问
7. WHEN 验证失败 THEN 系统 SHALL 标记为"未确认"而不是"漏洞不存在"

### Requirement 3: 多种攻击向量支持

**User Story:** 作为红队成员，我想要尝试多种攻击向量，因为同一个漏洞可能有多种利用方式。

#### Acceptance Criteria

1. WHEN 检测到Struts2 THEN 系统 SHALL 尝试S2-045, S2-057, S2-066等多个exploit
2. WHEN 检测到SQL注入 THEN 系统 SHALL 尝试UNION注入、布尔盲注、时间盲注
3. WHEN 检测到文件上传 THEN 系统 SHALL 尝试多种绕过方式（双扩展名、%00截断、MIME绕过）
4. WHEN 检测到反序列化 THEN 系统 SHALL 尝试多种gadget chain
5. WHEN 一个向量失败 THEN 系统 SHALL 自动尝试下一个向量
6. WHEN 所有向量都失败 THEN 系统 SHALL 报告"可能存在但无法验证"

### Requirement 4: 回调服务器集成

**User Story:** 作为红队成员，我想要使用回调服务器验证SSRF、XXE、反序列化等漏洞，因为这些漏洞的响应不会直接返回。

#### Acceptance Criteria

1. WHEN 启动扫描器 THEN 系统 SHALL 自动启动内置callback服务器
2. WHEN 测试SSRF THEN 系统 SHALL 生成唯一的callback URL并检查是否收到请求
3. WHEN 测试XXE THEN 系统 SHALL 使用DTD callback验证
4. WHEN 测试JNDI注入 THEN 系统 SHALL 启动LDAP服务器接收连接
5. WHEN 测试DNS外带 THEN 系统 SHALL 监听DNS查询
6. WHEN 收到callback THEN 系统 SHALL 自动标记漏洞为"已确认"
7. WHEN 扫描结束 THEN 系统 SHALL 显示所有callback记录

### Requirement 5: 国产应用专项Exploit库

**User Story:** 作为红队成员，我想要针对国产OA/ERP系统的专项exploit，因为这些系统在中国企业中广泛使用。

#### Acceptance Criteria

1. WHEN 检测到用友NC THEN 系统 SHALL 提供用友NC专项exploit（反序列化、SQL注入、文件上传）
2. WHEN 检测到泛微OA THEN 系统 SHALL 提供泛微专项exploit
3. WHEN 检测到致远OA THEN 系统 SHALL 提供致远专项exploit
4. WHEN 检测到通达OA THEN 系统 SHALL 提供通达专项exploit
5. WHEN 检测到蓝凌OA THEN 系统 SHALL 提供蓝凌专项exploit
6. WHEN 检测到禅道 THEN 系统 SHALL 提供禅道专项exploit
7. WHEN 检测到若依框架 THEN 系统 SHALL 提供若依专项exploit

### Requirement 6: Exploit链组合攻击

**User Story:** 作为红队成员，我想要组合多个漏洞形成攻击链，因为单个漏洞可能权限不足，需要组合利用。

#### Acceptance Criteria

1. WHEN 检测到信息泄露 THEN 系统 SHALL 尝试使用泄露的信息进行下一步攻击
2. WHEN 检测到SSRF THEN 系统 SHALL 尝试访问内网服务（Redis、MySQL、Actuator）
3. WHEN 检测到任意文件读取 THEN 系统 SHALL 尝试读取配置文件获取凭证
4. WHEN 检测到SQL注入 THEN 系统 SHALL 尝试写入webshell
5. WHEN 检测到文件上传 THEN 系统 SHALL 尝试上传webshell并访问
6. WHEN 检测到反序列化 THEN 系统 SHALL 尝试执行命令并回显
7. WHEN 攻击链成功 THEN 系统 SHALL 显示完整的攻击路径

### Requirement 7: 智能绕过技术

**User Story:** 作为红队成员，我想要自动尝试各种WAF/IDS绕过技术，因为目标系统可能有防护措施。

#### Acceptance Criteria

1. WHEN 检测到WAF拦截 THEN 系统 SHALL 自动尝试编码绕过（URL编码、双重编码、Unicode）
2. WHEN SQL注入被拦截 THEN 系统 SHALL 尝试注释符绕过、大小写混淆、内联注释
3. WHEN XSS被拦截 THEN 系统 SHALL 尝试标签变形、事件处理器、编码绕过
4. WHEN 命令注入被拦截 THEN 系统 SHALL 尝试变量拼接、通配符、换行符绕过
5. WHEN 文件上传被拦截 THEN 系统 SHALL 尝试MIME绕过、文件头伪造、双扩展名
6. WHEN 检测到CloudFlare THEN 系统 SHALL 尝试查找真实IP
7. WHEN 所有绕过失败 THEN 系统 SHALL 报告"存在防护措施"

### Requirement 8: 实战靶场验证

**User Story:** 作为红队成员，我想要在真实靶场上验证exploit的有效性，确保工具在实战中可用。

#### Acceptance Criteria

1. WHEN 开发新exploit THEN 系统 SHALL 在testphp.vulnweb.com上验证SQL注入
2. WHEN 开发Struts2 exploit THEN 系统 SHALL 在vulfocus/struts2-066上验证
3. WHEN 开发Log4j exploit THEN 系统 SHALL 在vulhub/log4j上验证
4. WHEN 开发Spring exploit THEN 系统 SHALL 在vulhub/spring4shell上验证
5. WHEN 开发Shiro exploit THEN 系统 SHALL 在vulhub/shiro上验证
6. WHEN 所有测试通过 THEN 系统 SHALL 标记exploit为"已验证"
7. WHEN 测试失败 THEN 系统 SHALL 记录失败原因并修复

### Requirement 9: Exploit报告增强

**User Story:** 作为红队成员，我想要详细的exploit报告，包括payload、响应、验证结果，方便向客户展示。

#### Acceptance Criteria

1. WHEN 漏洞被确认 THEN 系统 SHALL 生成详细的exploit报告
2. WHEN 生成报告 THEN 系统 SHALL 包含完整的HTTP请求和响应
3. WHEN 生成报告 THEN 系统 SHALL 包含payload说明和执行结果
4. WHEN 生成报告 THEN 系统 SHALL 包含漏洞危害分析
5. WHEN 生成报告 THEN 系统 SHALL 包含修复建议和参考链接
6. WHEN 生成报告 THEN 系统 SHALL 支持导出为PDF/HTML/Markdown
7. WHEN 生成报告 THEN 系统 SHALL 包含攻击时间线和攻击路径图

### Requirement 10: 持续更新CVE库

**User Story:** 作为红队成员，我想要系统自动更新最新的CVE和exploit，保持工具的时效性。

#### Acceptance Criteria

1. WHEN 系统启动 THEN 系统 SHALL 检查CVE数据库更新
2. WHEN 发现新CVE THEN 系统 SHALL 自动下载exploit模板
3. WHEN 更新CVE库 THEN 系统 SHALL 保留用户自定义的exploit
4. WHEN 更新失败 THEN 系统 SHALL 使用本地缓存继续工作
5. WHEN CVE被修复 THEN 系统 SHALL 标记为"已修复"但保留exploit
6. WHEN 用户添加自定义CVE THEN 系统 SHALL 支持导入导出
7. WHEN 显示CVE列表 THEN 系统 SHALL 按严重程度和时间排序

## Success Metrics

- **Exploit覆盖率**: 100+个CVE中至少80%有可用exploit
- **验证准确率**: 误报率 < 5%，漏报率 < 10%
- **攻击成功率**: 在真实靶场上成功率 > 90%
- **绕过成功率**: 对常见WAF的绕过成功率 > 60%
- **响应时间**: 单个exploit验证时间 < 5秒
- **报告质量**: 包含完整的攻击路径和验证证据

## Out of Scope

- 真实的破坏性攻击（如删除文件、加密数据）
- 持久化后门植入
- 横向移动和权限提升（仅限于初始访问验证）
- 社会工程学攻击
- 物理安全测试
- 0day漏洞挖掘（仅利用已知CVE）

## Technical Constraints

- 所有exploit必须使用无害命令
- 不得对目标系统造成实际破坏
- 必须支持超时和重试机制
- 必须记录所有攻击尝试日志
- 必须支持代理和自定义HTTP头
- 必须遵守网络安全法和相关法规

## References

- OWASP Testing Guide: https://owasp.org/www-project-web-security-testing-guide/
- Exploit-DB: https://www.exploit-db.com/
- Vulhub: https://github.com/vulhub/vulhub
- PayloadsAllTheThings: https://github.com/swisskyrepo/PayloadsAllTheThings
- HackTricks: https://book.hacktricks.xyz/
