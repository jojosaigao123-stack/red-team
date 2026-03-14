# 端口攻击功能修复方案 🔧

## 问题诊断

### 当前状态

**只有端口445有"一键攻击"按钮，但攻击失败**

原因:
1. ✅ 端口445（SMB）在可攻击端口列表中
2. ❌ 但没有实现SMB的攻击逻辑
3. ❌ 其他端口（135、139、5985）不在可攻击列表中

### 代码分析

**前端 (src/web/public/app.js)**:

```javascript
// 可攻击端口列表
const attackablePorts = {
    21: { name: 'FTP', type: 'ftp' },
    22: { name: 'SSH', type: 'ssh' },
    23: { name: 'Telnet', type: 'telnet' },
    3306: { name: 'MySQL', type: 'mysql' },
    5432: { name: 'PostgreSQL', type: 'postgresql' },
    1433: { name: 'MSSQL', type: 'mssql' },
    3389: { name: 'RDP', type: 'rdp' },
    445: { name: 'SMB', type: 'smb' }  // ← 在列表中
};

// 攻击函数
async function attackPort(port, type, serviceName, targetIP) {
    switch(type) {
      case 'telnet':  // ✅ 已实现
        result = await attackTelnet(target, port);
        break;
      case 'ftp':     // ✅ 已实现
        result = await attackFTP(target, port);
        break;
      case 'ssh':     // ✅ 已实现
        result = await attackSSH(target, port);
        break;
      case 'mysql':   // ✅ 已实现
      case 'postgresql':
      case 'mssql':
        result = await attackDatabase(target, port, type);
        break;
      default:        // ❌ SMB走到这里
        result = { success: false, message: '暂不支持此协议的自动攻击' };
    }
}
```

## 解决方案

### 方案1: 移除不支持的端口 (快速修复) ⚡

**优点**: 简单快速，不会误导用户
**缺点**: 减少了功能

**修改**: `src/web/public/app.js`

```javascript
// 只保留已实现的端口
const attackablePorts = {
    21: { name: 'FTP', type: 'ftp' },
    22: { name: 'SSH', type: 'ssh' },
    23: { name: 'Telnet', type: 'telnet' },
    3306: { name: 'MySQL', type: 'mysql' },
    5432: { name: 'PostgreSQL', type: 'postgresql' },
    1433: { name: 'MSSQL', type: 'mssql' },
    // 移除: 3389 (RDP), 445 (SMB)
};
```

### 方案2: 实现SMB攻击 (完整方案) 🎯

**优点**: 功能完整
**缺点**: 需要实现后端API

#### 2.1 添加SMB攻击API

**文件**: `backend/smb_api.py` (新建)

```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import asyncio

router = APIRouter(prefix="/api/smb", tags=["smb"])

class SMBExploitRequest(BaseModel):
    host: str
    port: int = 445
    timeout: int = 10

@router.post("/exploit")
async def exploit_smb(request: SMBExploitRequest):
    """SMB弱密码攻击"""
    try:
        # 常见SMB弱密码
        weak_credentials = [
            ('administrator', ''),
            ('administrator', 'admin'),
            ('administrator', 'password'),
            ('administrator', '123456'),
            ('admin', ''),
            ('admin', 'admin'),
            ('guest', ''),
        ]
        
        for username, password in weak_credentials:
            # 这里需要使用smbclient或impacket库
            # 简化版本：返回模拟结果
            pass
        
        return {
            'success': False,
            'message': 'SMB攻击功能开发中',
            'host': request.host,
            'port': request.port
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

#### 2.2 注册API路由

**文件**: `backend/main.py`

```python
# 导入SMB API
from smb_api import router as smb_router

# 注册路由
app.include_router(smb_router)
```

#### 2.3 添加前端攻击函数

**文件**: `src/web/public/app.js`

```javascript
// SMB攻击
async function attackSMB(host, port) {
  const response = await fetch(`${API_BASE}/api/smb/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      timeout: 10
    })
  });
  
  const result = await response.json();
  result.host = host;
  result.port = port;
  return result;
}

// 修改attackPort函数
async function attackPort(port, type, serviceName, targetIP) {
    switch(type) {
      case 'telnet':
        result = await attackTelnet(target, port);
        break;
      case 'ftp':
        result = await attackFTP(target, port);
        break;
      case 'ssh':
        result = await attackSSH(target, port);
        break;
      case 'mysql':
      case 'postgresql':
      case 'mssql':
        result = await attackDatabase(target, port, type);
        break;
      case 'smb':  // ← 新增
        result = await attackSMB(target, port);
        break;
      case 'rdp':  // ← 新增
        result = await attackRDP(target, port);
        break;
      default:
        result = { success: false, message: '暂不支持此协议的自动攻击' };
    }
}
```

### 方案3: 添加更多端口支持 🚀

**扩展可攻击端口列表**:

```javascript
const attackablePorts = {
    // 已实现
    21: { name: 'FTP', type: 'ftp' },
    22: { name: 'SSH', type: 'ssh' },
    23: { name: 'Telnet', type: 'telnet' },
    3306: { name: 'MySQL', type: 'mysql' },
    5432: { name: 'PostgreSQL', type: 'postgresql' },
    1433: { name: 'MSSQL', type: 'mssql' },
    
    // 待实现
    135: { name: 'MSRPC', type: 'msrpc' },
    139: { name: 'NetBIOS', type: 'netbios' },
    445: { name: 'SMB', type: 'smb' },
    3389: { name: 'RDP', type: 'rdp' },
    5985: { name: 'WinRM', type: 'winrm' },
    
    // 其他常见端口
    80: { name: 'HTTP', type: 'http' },
    443: { name: 'HTTPS', type: 'https' },
    8080: { name: 'HTTP-Proxy', type: 'http' },
    27017: { name: 'MongoDB', type: 'mongodb' },
    6379: { name: 'Redis', type: 'redis' },
};
```

## 推荐方案

### 立即修复 (方案1) ⚡

**移除不支持的端口，避免误导用户**

修改 `src/web/public/app.js` 第2287行左右:

```javascript
const attackablePorts = {
    21: { name: 'FTP', type: 'ftp' },
    22: { name: 'SSH', type: 'ssh' },
    23: { name: 'Telnet', type: 'telnet' },
    3306: { name: 'MySQL', type: 'mysql' },
    5432: { name: 'PostgreSQL', type: 'postgresql' },
    1433: { name: 'MSSQL', type: 'mssql' }
    // 移除: 3389 (RDP), 445 (SMB) - 未实现
};
```

### 后续开发 (方案2+3) 🎯

**逐步实现更多端口的攻击功能**

优先级:
1. **SMB (445)** - Windows常见服务
2. **RDP (3389)** - 远程桌面
3. **WinRM (5985)** - Windows远程管理
4. **Redis (6379)** - 常见未授权访问
5. **MongoDB (27017)** - 常见未授权访问

## 测试方法

### 测试当前功能

```bash
# 1. 重启服务器
python backend/main.py

# 2. 扫描目标
# 3. 查看哪些端口有"一键攻击"按钮
# 4. 点击按钮测试
```

### 预期结果

**修复前**:
- 端口445有按钮，但攻击失败 ❌
- 其他端口没有按钮

**修复后 (方案1)**:
- 端口445没有按钮 ✅
- 只有已实现的端口有按钮（21, 22, 23, 3306, 5432, 1433）

**修复后 (方案2)**:
- 端口445有按钮，攻击成功 ✅
- 显示SMB攻击结果

## 实现SMB攻击的技术方案

### 使用impacket库

```python
from impacket.smbconnection import SMBConnection

async def attack_smb(host, port, username, password):
    """SMB弱密码攻击"""
    try:
        # 连接SMB
        conn = SMBConnection(host, host, sess_port=port)
        
        # 尝试登录
        conn.login(username, password)
        
        # 列出共享
        shares = conn.listShares()
        
        return {
            'success': True,
            'credentials': {
                'username': username,
                'password': password
            },
            'shares': [share['shi1_netname'] for share in shares]
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': str(e)
        }
```

### 安装依赖

```bash
pip install impacket
```

## 总结

### ✅ 问题原因

1. 端口445在可攻击列表中
2. 但没有实现SMB攻击逻辑
3. 导致点击后显示"暂不支持"

### 📝 解决方案

**快速修复**: 移除未实现的端口（445, 3389）
**完整方案**: 实现SMB和RDP攻击功能

### 🎯 推荐操作

1. **立即**: 移除端口445和3389（避免误导）
2. **后续**: 实现SMB攻击功能
3. **扩展**: 添加更多端口支持

**现在你知道为什么只有一个端口有按钮，而且还失败了！** 🔧
