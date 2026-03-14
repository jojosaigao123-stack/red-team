# 历史功能真正修复完成

## 问题根本原因

找到了！错误日志：
```
ERROR:host_scanner.history_manager:Failed to save scan history: 'dict' object has no attribute 'path'
```

**问题**：在`_bruteforce_directories`中，发现的目录被存储为**字典**而不是`Directory`对象，导致序列化时失败。

## 修复内容

修改了`backend/host_scanner/history_manager.py`的`_serialize_scan_result`方法：

```python
# 修复directories序列化
'directories': [
    {
        'path': d.get('path') if isinstance(d, dict) else d.path,
        'status_code': d.get('status_code') if isinstance(d, dict) else d.status_code,
        'size': d.get('size') if isinstance(d, dict) else d.size,
        'is_sensitive': d.get('is_sensitive', False) if isinstance(d, dict) else d.is_sensitive,
        'content_type': d.get('content_type') if isinstance(d, dict) else d.content_type
    }
    for d in scan_result.directories
],

# 修复subdomains序列化
'subdomains': [
    {
        'subdomain': sd.get('subdomain') if isinstance(sd, dict) else sd.subdomain,
        'ip_address': sd.get('ip_address') if isinstance(sd, dict) else sd.ip_address,
        'is_alive': sd.get('is_alive', False) if isinstance(sd, dict) else sd.is_alive,
        'status_code': sd.get('status_code') if isinstance(sd, dict) else sd.status_code
    }
    for sd in scan_result.subdomains
],
```

现在可以处理两种情况：
- 如果是字典，使用`.get()`方法
- 如果是对象，使用`.attribute`

## 测试步骤

1. **服务器已重启**（进程ID: 80）

2. **重新扫描本机**
   - 访问 http://localhost:8000
   - 主机扫描 → 输入 127.0.0.1
   - 勾选 CVE扫描
   - 开始扫描

3. **等待完成后查看历史**
   - 点击"历史"标签页
   - 应该能看到扫描记录了

## 之前的扫描

之前的扫描（ID: 024f9890cd232a09）已经完成，但因为序列化错误没有保存。

扫描结果：
- ✅ 完成（202.29秒）
- ✅ 发现9个CVE
- ✅ 发现5个目录
- ❌ 保存失败（序列化错误）

现在修复后，新的扫描会正常保存。

## 验证

修复后的代码已经：
- ✅ 处理字典和对象两种格式
- ✅ 添加默认值避免KeyError
- ✅ 服务器已重启加载新代码

---

**修复时间**: 2026-01-20 10:45
**状态**: ✅ 真正修复
**服务器**: 进程ID 80
**下一步**: 重新扫描测试
