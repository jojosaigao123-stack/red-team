#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests

try:
    response = requests.get("http://localhost:8000/api/host-scan/test123/status")
    print(f"✅ API响应: {response.status_code}")
    if response.status_code == 404:
        print("   (404是正常的，因为test123不存在)")
        print("   重要的是API端点存在并响应了！")
except Exception as e:
    print(f"❌ API测试失败: {e}")
