#!/usr/bin/env python3
"""
CVE无害化验证功能测试脚本
"""

import asyncio
import sys
from exploit_executor import exploit_executor
from cve_exploits import get_all_exploits, get_exploit
from security_filter import validate_command, check_rate_limit


async def test_command_validation():
    """测试命令验证"""
    print("\n=== 测试命令验证 ===")
    
    # 测试安全命令
    safe_commands = ['whoami', 'pwd', 'hostname', 'id', 'echo test']
    for cmd in safe_commands:
        is_safe, error = validate_command(cmd)
        status = "✅" if is_safe else "❌"
        print(f"{status} {cmd}: {error or '通过'}")
    
    # 测试危险命令
    dangerous_commands = ['rm -rf /', 'dd if=/dev/zero', 'DROP TABLE users']
    for cmd in dangerous_commands:
        is_safe, error = validate_command(cmd)
        status = "✅" if not is_safe else "❌"
        print(f"{status} {cmd}: {error or '应该被拦截但未拦截！'}")


def test_cve_database():
    """测试CVE数据库"""
    print("\n=== 测试CVE数据库 ===")
    
    exploits = get_all_exploits()
    print(f"总共加载了 {len(exploits)} 个CVE exploit")
    
    print("\n按类型分类:")
    types = {}
    for exploit in exploits:
        types[exploit.type] = types.get(exploit.type, 0) + 1
    
    for exploit_type, count in types.items():
        print(f"  - {exploit_type}: {count} 个")
    
    print("\n示例CVE:")
    for exploit in exploits[:5]:
        print(f"  - {exploit.cve_id}: {exploit.name}")


async def test_rate_limit():
    """测试速率限制"""
    print("\n=== 测试速率限制 ===")
    
    user_id = "test_user"
    
    # 尝试11次请求（限制是10次）
    for i in range(11):
        is_allowed, error = check_rate_limit(user_id)
        if is_allowed:
            print(f"✅ 请求 {i+1}: 允许")
        else:
            print(f"❌ 请求 {i+1}: 被限制 - {error}")


async def test_exploit_generation():
    """测试exploit生成"""
    print("\n=== 测试Exploit生成 ===")
    
    # 测试Struts2 S2-045
    exploit = get_exploit("CVE-2017-5638")
    if exploit:
        print(f"\nCVE: {exploit.cve_id}")
        print(f"名称: {exploit.name}")
        print(f"类型: {exploit.type}")
        print(f"严重程度: {exploit.severity}")
        
        # 生成payload
        payload = exploit.generate_payload(command="whoami")
        print(f"\nPayload (前100字符):")
        print(payload[:100] + "...")
    else:
        print("❌ 未找到CVE-2017-5638")


async def test_mock_verification():
    """测试模拟验证（不实际发送请求）"""
    print("\n=== 测试模拟验证 ===")
    
    print("注意: 这只是测试代码逻辑，不会实际发送请求")
    print("要测试实际验证，请使用真实的漏洞目标")
    
    # 显示如何使用
    print("\n使用示例:")
    print("```python")
    print("result = await exploit_executor.execute_rce_exploit(")
    print("    cve_id='CVE-2017-5638',")
    print("    target_url='http://vulnerable-target.com',")
    print("    command='whoami'")
    print(")")
    print("print(f'漏洞存在: {result.vulnerable}')")
    print("print(f'命令输出: {result.output}')")
    print("```")


async def main():
    """主函数"""
    print("=" * 60)
    print("CVE无害化验证功能 - 测试脚本")
    print("=" * 60)
    
    # 运行所有测试
    test_cve_database()
    await test_command_validation()
    await test_rate_limit()
    await test_exploit_generation()
    await test_mock_verification()
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)
    
    print("\n📚 使用文档: backend/CVE_HARMLESS_VERIFICATION.md")
    print("🚀 启动服务: python backend/main.py")
    print("🌐 访问界面: http://localhost:8000")


if __name__ == "__main__":
    asyncio.run(main())
