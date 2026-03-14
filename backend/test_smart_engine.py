#!/usr/bin/env python3
"""测试智能 Payload 引擎"""
from smart_payload_engine import SmartPayloadEngine

# 创建引擎
engine = SmartPayloadEngine()

# 测试目标
test_url = "http://testphp.vulnweb.com/showimage.php?file=./pictures/3.jpg"
param_name = "file"

print("="*80)
print("测试智能 Payload 引擎")
print("="*80)

# 执行三层验证
result = engine.verify_vulnerability('path_traversal', test_url, param_name)

if result:
    print("\n" + "="*80)
    print("✅✅✅ 验证成功！")
    print("="*80)
    print(f"成功的 Payload: {result.payload}")
    print(f"验证方法: {result.method}")
    print(f"置信度: {result.confidence * 100:.1f}%")
    print(f"响应长度: {result.response_length} bytes")
    print(f"证据: {', '.join(result.evidence)}")
    print(f"\n响应片段:")
    print("-" * 80)
    print(result.response_snippet)
    print("-" * 80)
else:
    print("\n" + "="*80)
    print("❌ 验证失败")
    print("="*80)
    print("所有三层验证都无法确认漏洞存在")
