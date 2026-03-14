#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试登录爆破功能
"""

import asyncio
from login_bruteforce import LoginBruteforcer


async def test_form_detection():
    """测试表单识别"""
    print("=" * 60)
    print("测试1: 登录表单识别")
    print("=" * 60)
    
    bruteforcer = LoginBruteforcer()
    
    # 测试用例1: 标准登录表单
    form1 = {
        'action': '/login',
        'method': 'POST',
        'inputs': [
            {'name': 'username', 'type': 'text'},
            {'name': 'password', 'type': 'password'},
        ]
    }
    
    result1 = bruteforcer.is_login_form(form1)
    print(f"✓ 标准登录表单: {result1} (期望: True)")
    
    # 测试用例2: 邮箱登录表单
    form2 = {
        'action': '/auth',
        'method': 'POST',
        'inputs': [
            {'name': 'email', 'type': 'email'},
            {'name': 'pwd', 'type': 'password'},
        ]
    }
    
    result2 = bruteforcer.is_login_form(form2)
    print(f"✓ 邮箱登录表单: {result2} (期望: True)")
    
    # 测试用例3: 非登录表单（搜索表单）
    form3 = {
        'action': '/search',
        'method': 'GET',
        'inputs': [
            {'name': 'q', 'type': 'text'},
            {'name': 'submit', 'type': 'submit'},
        ]
    }
    
    result3 = bruteforcer.is_login_form(form3)
    print(f"✓ 搜索表单: {result3} (期望: False)")
    
    # 测试用例4: 中文字段名
    form4 = {
        'action': '/login',
        'method': 'POST',
        'inputs': [
            {'name': '用户名', 'type': 'text'},
            {'name': '密码', 'type': 'password'},
        ]
    }
    
    result4 = bruteforcer.is_login_form(form4)
    print(f"✓ 中文字段名表单: {result4} (期望: True)")
    
    print()


async def test_field_extraction():
    """测试字段提取"""
    print("=" * 60)
    print("测试2: 表单字段提取")
    print("=" * 60)
    
    bruteforcer = LoginBruteforcer()
    
    # 测试表单
    form = {
        'action': '/login',
        'method': 'POST',
        'inputs': [
            {'name': 'username', 'type': 'text'},
            {'name': 'password', 'type': 'password'},
            {'name': 'csrf_token', 'type': 'hidden', 'value': 'abc123'},
            {'name': 'remember', 'type': 'checkbox', 'value': '1'},
        ]
    }
    
    fields = bruteforcer.extract_form_fields(form)
    print(f"提取的字段:")
    for key, value in fields.items():
        print(f"  {key}: {value}")
    
    print()


async def test_password_dictionary():
    """测试密码字典"""
    print("=" * 60)
    print("测试3: 密码字典")
    print("=" * 60)
    
    bruteforcer = LoginBruteforcer()
    
    print(f"内置用户名数量: {len(bruteforcer.COMMON_USERNAMES)}")
    print(f"前10个用户名: {bruteforcer.COMMON_USERNAMES[:10]}")
    print()
    
    print(f"内置密码数量: {len(bruteforcer.COMMON_PASSWORDS)}")
    print(f"前10个密码: {bruteforcer.COMMON_PASSWORDS[:10]}")
    print()
    
    total_combinations = len(bruteforcer.COMMON_USERNAMES) * len(bruteforcer.COMMON_PASSWORDS)
    print(f"总组合数: {total_combinations}")
    print(f"默认最大尝试次数: {bruteforcer.max_attempts}")
    print()


async def test_success_detection():
    """测试登录成功判断逻辑"""
    print("=" * 60)
    print("测试4: 登录成功判断")
    print("=" * 60)
    
    bruteforcer = LoginBruteforcer()
    
    # 测试用例1: 302重定向到dashboard
    result1 = bruteforcer._is_login_successful(
        status=302,
        text="",
        headers={'Location': '/dashboard'}
    )
    print(f"✓ 302重定向到dashboard: {result1} (期望: True)")
    
    # 测试用例2: 302重定向回登录页
    result2 = bruteforcer._is_login_successful(
        status=302,
        text="",
        headers={'Location': '/login'}
    )
    print(f"✓ 302重定向回登录页: {result2} (期望: False)")
    
    # 测试用例3: 200响应，包含"欢迎"
    result3 = bruteforcer._is_login_successful(
        status=200,
        text="<html><body>欢迎回来，管理员</body></html>",
        headers={'Set-Cookie': 'session=abc123'}
    )
    print(f"✓ 200响应包含欢迎: {result3} (期望: True)")
    
    # 测试用例4: 200响应，包含"错误"
    result4 = bruteforcer._is_login_successful(
        status=200,
        text="<html><body>用户名或密码错误</body></html>",
        headers={}
    )
    print(f"✓ 200响应包含错误: {result4} (期望: False)")
    
    # 测试用例5: 200响应，设置session cookie，无错误信息
    result5 = bruteforcer._is_login_successful(
        status=200,
        text="<html><body><a href='/logout'>退出</a></body></html>",
        headers={'Set-Cookie': 'session_id=xyz789; HttpOnly'}
    )
    print(f"✓ 200响应有session无错误: {result5} (期望: True)")
    
    print()


async def test_real_bruteforce():
    """测试真实爆破（需要测试目标）"""
    print("=" * 60)
    print("测试5: 真实爆破测试")
    print("=" * 60)
    
    print("⚠️  此测试需要真实的登录页面")
    print("⚠️  请确保你有权限测试目标网站")
    print()
    
    # 示例：如果你有测试环境，可以取消注释下面的代码
    """
    bruteforcer = LoginBruteforcer(max_attempts=5, delay=0.1)
    
    test_form = {
        'action': '/login',
        'method': 'POST',
        'inputs': [
            {'name': 'username', 'type': 'text'},
            {'name': 'password', 'type': 'password'},
        ]
    }
    
    result = await bruteforcer.brute_force(
        url='http://localhost:8080/login',
        form=test_form,
        usernames=['admin', 'test'],
        passwords=['admin', '123456', 'password']
    )
    
    print(f"爆破结果:")
    print(f"  成功: {result['success']}")
    print(f"  尝试次数: {result['attempts']}")
    if result['success']:
        print(f"  成功凭据: {result['successful_credentials']}")
    """
    
    print("跳过真实爆破测试（需要测试目标）")
    print()


async def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("登录爆破功能测试")
    print("=" * 60 + "\n")
    
    await test_form_detection()
    await test_field_extraction()
    await test_password_dictionary()
    await test_success_detection()
    await test_real_bruteforce()
    
    print("=" * 60)
    print("所有测试完成！")
    print("=" * 60)


if __name__ == '__main__':
    asyncio.run(main())
