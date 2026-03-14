# 🚀 Windows服务攻击 - 快速参考

## ✅ 已安装的依赖
```bash
✅ paramiko 4.0.0    # SSH攻击
✅ impacket 0.13.0   # SMB攻击
✅ pywinrm 0.5.0     # WinRM攻击
```

---

## 🔥 可用的真实攻击

| 端口 | 服务 | 状态 | 库 |
|------|------|------|-----|
| 23 | Telnet | ✅ 完全可用 | telnetlib |
| 21 | FTP | ✅ 完全可用 | ftplib |
| 22 | SSH | ✅ 完全可用 ✨ | paramiko |
| 445 | SMB | ✅ 完全可用 ✨ | impacket |
| 5985 | WinRM | ✅ 完全可用 ✨ | pywinrm |
| 3389 | RDP | ⚠️ 检测+建议 | hydra |

**✨ = 新增**

---

## 📡 API端点

### SSH (端口22)
```bash
POST /api/ssh/exploit
POST /api/ssh/brute-force
POST /api/ssh/execute
```

### SMB (端口445)
```bash
POST /api/windows/smb/exploit
POST /api/windows/smb/execute
```

### WinRM (端口5985)
```bash
POST /api/windows/winrm/exploit
POST /api/windows/winrm/execute
```

### FTP (端口21)
```bash
POST /api/ftp/exploit
POST /api/ftp/brute-force
POST /api/ftp/list
POST /api/ftp/download
POST /api/ftp/read
```

### Telnet (端口23)
```bash
POST /api/telnet/exploit
POST /api/telnet/brute-force
```

---

## 🎯 快速使用

### 1. 启动服务器
```bash
cd backend
restart_with_new_attacks.bat
```

### 2. 测试功能
```bash
python test_all_attacks.py
```

### 3. 测试API
```bash
python test_new_apis.py
```

---

## 💻 使用示例

### SSH攻击
```json
POST /api/ssh/exploit
{
  "host": "10.129.x.x",
  "username": "root",
  "password": "password",
  "command": "cat /root/flag.txt"
}
```

### SMB攻击
```json
POST /api/windows/smb/exploit
{
  "host": "10.129.x.x",
  "port": 445
}
```

### WinRM攻击
```json
POST /api/windows/winrm/exploit
{
  "host": "10.129.x.x",
  "port": 5985
}
```

---

## 🎉 总结

- ✅ 5个可以拿shell的真实攻击
- ✅ 所有依赖已安装
- ✅ 所有API已注册
- ✅ 前端已集成

**准备好打HTB了！** 🚀
