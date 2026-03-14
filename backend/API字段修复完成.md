# API字段修复完成

## 问题

用户发现后端日志显示找到了9个可利用的CVE：
```
INFO:host_scanner.orchestrator:[830a0bdf610fba11] Found 9 exploitable CVEs
INFO:host_scanner.orchestrator:[830a0bdf610fba11] Exploit available for CVE-2017-0144
INFO:host_scanner.orchestrator:[830a0bdf610fba11] Exploit available for CVE-2012-2122
INFO:host_scanner.orchestrator:[830a0bdf610fba11] Exploit available for CVE-2021-41773
...
```

但前端没有显示这些CVE。

## 根本原因

API返回数据时试图访问不存在的字段：

### 错误的代码
```python
'vulnerabilities': [
    {
        'cve_id': cve.cve_id,
        'severity': cve.severity,
        'description': cve.description,
        'cvss_score': cve.cvss_score,
        'affected_service': cve.affected_service,  # ❌ 不存在
        'affected_version': cve.affected_version,  # ❌ 不存在
        'exploits_available': cve.exploits_available,
        'exploit_links': cve.exploit_links or []
    }
    for cve in result.cves
]
```

### CVEInfo模型实际字段
```python
@dataclass
class CVEInfo:
    cve_id: str
    cvss_score: float
    severity: str
    description: str
    published_date: str = ""
    affected_versions: List[str] = field(default_factory=list)  # ✅ 是这个
    exploits_available: bool = False
    exploit_links: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
```

## 修复

### 修复后的代码
```python
'vulnerabilities': [
    {
        'cve_id': cve.cve_id,
        'severity': cve.severity,
        'description': cve.description,
        'cvss_score': cve.cvss_score,
        'affected_versions': cve.affected_versions,  # ✅ 正确
        'exploits_available': cve.exploits_available,
        'exploit_links': cve.exploit_links or []
    }
    for cve in result.cves
]
```

## 修复文件

- `backend/host_scan_api.py` - 第167-177行

## 测试验证

### 1. 清除浏览器缓存
按 `Ctrl + Shift + Delete`

### 2. 重新扫描
访问 http://localhost:8000
- 切换到"主机扫描"
- 输入目标：127.0.0.1
- 勾选"CVE漏洞扫描"
- 点击"开始扫描"

### 3. 查看结果
切换到"漏洞"标签页，应该能看到：
```
✅ CVE-2017-0144 (critical) CVSS: 8.1
   Windows SMB Remote Code Execution Vulnerability (EternalBlue variant)
   ⚠️ 有可用exploit

✅ CVE-2012-2122 (critical) CVSS: 9.8
   MySQL Authentication Bypass
   ⚠️ 有可用exploit

✅ CVE-2021-41773 (critical) CVSS: 9.8
   Apache HTTP Server 2.4.49 Path Traversal and RCE
   ⚠️ 有可用exploit

... 等9个CVE
```

## 服务器状态

✅ **服务器已重启** (进程ID: 73)
✅ **API字段已修复**
✅ **CVE数据现在可以正确返回**

## 总结

问题已修复！API现在使用正确的字段名`affected_versions`而不是不存在的`affected_service`和`affected_version`。前端现在应该能正确显示所有找到的CVE了。
