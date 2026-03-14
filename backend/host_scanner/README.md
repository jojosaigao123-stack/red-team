# HTB主机渗透测试系统

专为HackTheBox等CTF平台设计的自动化主机渗透测试工具。

## 功能特性

### ✅ 已实现（Phase 1）
- **目标解析**: 支持IP、域名、CIDR、IP范围
- **端口扫描**: 快速/标准/完整/隐蔽/HTB模式
- **服务检测**: 自动识别服务类型和版本
- **OS识别**: 多种方法识别操作系统
- **实时进度**: 事件系统支持实时进度推送
- **批量扫描**: 支持多目标并行扫描

### 🚧 开发中（Phase 2-5）
- CVE漏洞扫描
- Web应用扫描
- 子域名枚举
- 目录爆破
- 弱密码测试
- 漏洞利用
- 报告生成

## 快速开始

### 安装依赖

```bash
# 安装nmap（必需）
# Ubuntu/Debian
sudo apt install nmap

# macOS
brew install nmap

# Windows
# 下载安装包: https://nmap.org/download.html
```

### 基本使用

```python
import asyncio
from host_scanner import get_orchestrator, ScanConfig, ScanMode

async def scan_target():
    # 创建配置
    config = ScanConfig(
        scan_mode=ScanMode.QUICK,
        enable_service_detection=True,
        enable_os_detection=True
    )
    
    # 启动扫描
    orchestrator = get_orchestrator()
    scan_id = await orchestrator.scan_host("10.129.95.90", config)
    
    # 获取结果
    result = await orchestrator.get_scan_result(scan_id)
    print(f"发现 {len(result.open_ports)} 个开放端口")

asyncio.run(scan_target())
```

### 命令行测试

```bash
cd backend
python test_host_scanner.py 10.129.95.90
```

## 扫描模式

| 模式 | 端口范围 | 速度 | 适用场景 |
|------|---------|------|---------|
| QUICK | TOP 100 | 快 | 快速侦察 |
| STANDARD | TOP 1000 | 中 | 常规扫描 |
| FULL | 1-65535 | 慢 | 完整扫描 |
| STEALTH | TOP 1000 | 很慢 | 规避检测 |
| HTB | TOP 1000 | 中 | HTB优化 |

## 架构设计

```
HostScannerOrchestrator (编排器)
    ├── PortScanner (端口扫描)
    ├── ServiceDetector (服务检测)
    ├── OSDetector (OS检测)
    ├── CVEScanner (CVE扫描) [待实现]
    ├── WebScanner (Web扫描) [待实现]
    └── ExploitModule (漏洞利用) [待实现]
```

## 核心组件

### 1. HostScannerOrchestrator
扫描流程编排器，负责协调各个扫描模块。

### 2. PortScanner
使用nmap进行端口扫描，支持TCP/UDP扫描。

### 3. ServiceDetector
检测服务类型、版本、banner信息。

### 4. OSDetector
通过多种方法识别操作系统。

## 数据模型

### ScanConfig
扫描配置，包含所有扫描参数。

### ScanResult
扫描结果，包含所有发现的信息。

### OpenPort
开放端口信息。

### ServiceInfo
服务详细信息。

### OSInfo
操作系统信息。

## API示例

### 启动扫描
```python
scan_id = await orchestrator.scan_host(target, config)
```

### 获取进度
```python
progress = await orchestrator.get_scan_progress(scan_id)
print(f"进度: {progress.progress}%")
```

### 获取结果
```python
result = await orchestrator.get_scan_result(scan_id)
print(f"开放端口: {len(result.open_ports)}")
```

### 停止扫描
```python
await orchestrator.stop_scan(scan_id)
```

## 事件系统

支持实时事件推送：

```python
def on_event(event):
    if event.type == 'port_found':
        print(f"发现端口: {event.data['port']}")
    elif event.type == 'service_detected':
        print(f"检测到服务: {event.data['service']}")

orchestrator.register_event_callback(scan_id, on_event)
```

## 性能

- 快速扫描: ~30-60秒
- 标准扫描: ~2-5分钟
- 完整扫描: ~15-30分钟

## 安全注意事项

⚠️ **重要**: 仅在授权的环境中使用此工具

- 仅扫描授权目标
- 遵守当地法律法规
- 使用合理的扫描速率
- 记录所有扫描活动

## 开发进度

查看 [PHASE1_PROGRESS.md](./PHASE1_PROGRESS.md) 了解详细进度。

## 许可证

仅用于教育和授权的渗透测试目的。

## 贡献

欢迎提交Issue和Pull Request。
