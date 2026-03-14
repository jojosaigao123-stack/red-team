# ✅ 服务版本显示功能已添加

## 问题

HTB靶机需要提交FTP版本信息，但扫描结果页面上没有显示服务版本。

## 解决方案

### 1. 后端已有功能

**服务检测器 (backend/host_scanner/service_detector.py):**
- ✅ 使用 `nmap -sV` 进行服务版本检测
- ✅ 版本检测强度设置为 7 (0-9)
- ✅ 解析XML输出获取版本信息
- ✅ 支持banner抓取作为fallback

**Orchestrator (backend/host_scanner/orchestrator.py):**
- ✅ 在端口扫描后自动调用服务检测
- ✅ 发送 `service_detected` 事件，包含版本信息

**事件数据格式：**
```python
{
    'port': 21,
    'service': 'ftp',
    'version': 'vsftpd 3.0.3'
}
```

### 2. 前端修改

#### 修改1: 端口列表显示版本

**位置:** `src/web/public/app.js` - `addPortToList()` 函数

**修改前:**
```javascript
<span class="port-service">${portData.service || 'unknown'}</span>
```

**修改后:**
```javascript
let serviceDisplay = portData.service || 'unknown';
if (portData.version && portData.version.trim()) {
  serviceDisplay += ` <span style="color: #94a3b8; font-size: 12px;">(${escapeHtml(portData.version)})</span>`;
}
<span class="port-service">${serviceDisplay}</span>
```

#### 修改2: 实时更新版本信息

**新增函数:** `updatePortVersion(port, serviceName, version)`

**功能:**
- 在服务检测完成后更新端口列表
- 查找对应端口的DOM元素
- 更新服务名称和版本显示

**代码:**
```javascript
function updatePortVersion(port, serviceName, version) {
  const portItems = hostElements.portsList.querySelectorAll('.port-item');
  
  for (const item of portItems) {
    const portNumber = item.querySelector('.port-number');
    if (portNumber && parseInt(portNumber.textContent) === port) {
      const serviceSpan = item.querySelector('.port-service');
      if (serviceSpan) {
        let serviceDisplay = serviceName || 'unknown';
        if (version && version.trim()) {
          serviceDisplay += ` <span style="color: #94a3b8; font-size: 12px;">(${escapeHtml(version)})</span>`;
        }
        serviceSpan.innerHTML = serviceDisplay;
      }
      break;
    }
  }
}
```

#### 修改3: 处理service_detected事件

**修改前:**
```javascript
case 'service_detected':
  addHostLog('success', `检测到服务: ${event.data.service} ${event.data.version}`);
  break;
```

**修改后:**
```javascript
case 'service_detected':
  // 更新端口列表中的版本信息
  updatePortVersion(event.data.port, event.data.service, event.data.version);
  addHostLog('success', `检测到服务: ${event.data.service} ${event.data.version || ''}`);
  break;
```

## 显示效果

### 扫描过程

**阶段1: 端口扫描完成**
```
端口列表:
┌─────────────────────────────────┐
│ 21  tcp  ftp                    │
│ 22  tcp  ssh                    │
│ 80  tcp  http                   │
└─────────────────────────────────┘
```

**阶段2: 服务检测完成（实时更新）**
```
端口列表:
┌─────────────────────────────────┐
│ 21  tcp  ftp (vsftpd 3.0.3)     │
│ 22  tcp  ssh (OpenSSH 8.2p1)    │
│ 80  tcp  http (nginx 1.18.0)    │
└─────────────────────────────────┘
```

### 日志输出

```
[14:23:45] 发现开放端口: 21/tcp
[14:23:45] 发现开放端口: 22/tcp
[14:23:45] 发现开放端口: 80/tcp
[14:23:50] 检测到服务: ftp vsftpd 3.0.3
[14:23:51] 检测到服务: ssh OpenSSH 8.2p1
[14:23:52] 检测到服务: http nginx 1.18.0
```

## HTB使用场景

### 问题: "From your scans, what version is FTP running on the target?"

**步骤:**
1. 扫描HTB靶机
2. 等待服务检测完成
3. 查看端口21的版本信息
4. 复制版本号提交

**示例:**
```
端口列表显示:
21  tcp  ftp (vsftpd 3.0.3)

答案: vsftpd 3.0.3
```

## 技术细节

### Nmap服务检测

**命令:**
```bash
nmap -sV -p 21,22,80 --version-intensity 7 -T4 -Pn -oX - <target>
```

**参数说明:**
- `-sV`: 服务版本检测
- `--version-intensity 7`: 检测强度 (0-9，越高越准确但越慢)
- `-T4`: 时序模板 (快速扫描)
- `-Pn`: 跳过主机发现
- `-oX -`: XML输出到stdout

**XML输出示例:**
```xml
<port protocol="tcp" portid="21">
  <state state="open"/>
  <service name="ftp" product="vsftpd" version="3.0.3" method="probed" conf="10">
    <cpe>cpe:/a:vsftpd:vsftpd:3.0.3</cpe>
  </service>
</port>
```

### 版本信息提取

**Python代码:**
```python
service_elem = port.find('service')
if service_elem is not None:
    service_name = service_elem.get('name', 'unknown')
    product = service_elem.get('product', '')
    version = service_elem.get('version', '')
    
    # 构建完整版本字符串
    full_version = ' '.join(filter(None, [product, version]))
    # 结果: "vsftpd 3.0.3"
```

### Banner抓取 (Fallback)

如果nmap失败，使用banner抓取：

```python
async def get_banner(self, target: str, port: int) -> str:
    reader, writer = await asyncio.open_connection(target, port)
    banner = await reader.read(1024)
    return banner.decode('utf-8', errors='ignore').strip()
```

**FTP Banner示例:**
```
220 (vsFTPd 3.0.3)
```

**版本提取:**
```python
def extract_version(banner: str) -> Optional[str]:
    patterns = [
        r'(\d+\.\d+\.\d+)',  # x.y.z
        r'(\d+\.\d+)',       # x.y
        r'v(\d+\.\d+\.\d+)', # vx.y.z
        r'version\s+(\d+\.\d+)',  # version x.y
    ]
    for pattern in patterns:
        match = re.search(pattern, banner, re.IGNORECASE)
        if match:
            return match.group(1)
    return None
```

## 测试

### 测试步骤

1. **启动服务器**
   ```bash
   cd backend
   python main.py
   ```

2. **打开浏览器**
   ```
   http://localhost:8000
   ```

3. **扫描目标**
   - 切换到"主机扫描"标签
   - 输入目标IP
   - 选择扫描模式（标准或完整）
   - 点击"开始扫描"

4. **观察结果**
   - 端口扫描完成后，端口列表显示服务名
   - 服务检测完成后，版本信息实时更新
   - 日志显示详细的服务和版本信息

### 测试用例

#### 测试1: FTP服务
```
目标: HTB Meow靶机
端口: 21
预期显示: ftp (vsftpd 3.0.3)
```

#### 测试2: SSH服务
```
目标: 任意Linux服务器
端口: 22
预期显示: ssh (OpenSSH 8.2p1 Ubuntu 4ubuntu0.1)
```

#### 测试3: HTTP服务
```
目标: 任意Web服务器
端口: 80
预期显示: http (nginx 1.18.0)
```

#### 测试4: MySQL服务
```
目标: MySQL服务器
端口: 3306
预期显示: mysql (MySQL 5.7.33)
```

## 常见问题

### Q1: 版本信息显示为空

**原因:**
- 服务没有返回版本信息
- Nmap检测失败
- Banner抓取失败

**解决:**
- 增加 `--version-intensity` 参数
- 检查网络连接
- 查看日志了解详细错误

### Q2: 版本信息不准确

**原因:**
- 服务伪装了版本信息
- Banner信息被修改

**解决:**
- 使用更高的检测强度
- 手动验证版本

### Q3: 服务检测很慢

**原因:**
- 版本检测需要时间
- 网络延迟

**优化:**
- 降低 `--version-intensity`
- 减少扫描端口数量
- 使用快速扫描模式

## 总结

✅ **已完成:**
- 后端服务版本检测 (nmap -sV)
- 前端版本信息显示
- 实时更新机制
- Banner抓取fallback

✅ **显示位置:**
- 端口列表 (实时更新)
- 服务列表 (详细信息)
- 扫描日志 (事件记录)

✅ **HTB适用:**
- 可以直接看到FTP版本
- 可以看到所有服务版本
- 满足HTB题目要求

🎯 **使用方法:**
1. 刷新浏览器 (Ctrl+F5)
2. 扫描目标
3. 等待服务检测完成
4. 查看端口列表中的版本信息

---

_功能完成时间: 2025-01-21_  
_状态: ✅ 完全实现，可以使用_
