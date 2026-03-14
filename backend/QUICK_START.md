# 🔥 Red Team - 快速开始

## 已完成
✅ 5个Payload Generator (125+ payload)
✅ 支持Struts2, Spring, Log4j, 用友NC等
✅ RCE, SQL注入, XXE, SSRF, 反序列化

## 立即测试

```bash
cd backend

# 测试RCE
python payload_generators/rce_generator.py

# 测试SQL注入
python payload_generators/sqli_generator.py

# 测试Log4j
python payload_generators/deser_generator.py
```

## 使用示例

```python
from payload_generators.rce_generator import RCEPayloadGenerator
gen = RCEPayloadGenerator()
payloads = gen.generate_java_rce('whoami', 'struts2')
print(payloads[0])
```

## 下一步
- Callback Server (验证SSRF/XXE)
- Exploit Engine (自动生成)
- 集成到scanner.py

## 当前能力: 🔥🔥🔥 (3/5星)
Payload生成: ⭐⭐⭐⭐⭐
CVE覆盖: ⭐⭐⭐⭐
自动验证: ⭐⭐ (待实现)
