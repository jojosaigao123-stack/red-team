# 修复：攻击成功后无Shell/后续操作的问题

## 🎯 问题确认
确实如你所说，之前的版本在 SMB 和 WinRM 攻击成功后，虽然获取了凭据，但前端界面没有显示"Web Shell"或"命令执行"的入口。这导致攻击成功后无法进行后续的渗透操作。

## ✅ 已修复内容

### 后端 (Backend)
- 修改了 `windows_services_api.py`:
  - 重构了 `execute_smb_command`，现在支持 JSON Body 传参。
  - 重构了 `execute_winrm_command`，同样支持 JSON Body 传参。
  - 这确保了前端可以通过标准的 POST 请求发送命令。

### 前端 (Frontend)
- 修改了 `src/web/public/app.js`:
  - **新增按钮**: 在 `getInteractiveButtons` 中添加了对 `SMB` 和 `WinRM` 的支持。
    - SMB 成功后显示: `🖥️ 打开Web Shell (PsExec)`
    - WinRM 成功后显示: `🖥️ 打开Web Shell (WinRM)`
  - **命令执行**: 更新了 `executeShellCommand` 函数，现在可以正确处理 SMB 和 WinRM 的命令执行请求，调用对应的后端 API。

## 🚀 如何验证

1. **重新加载页面**: 刷新浏览器以加载最新的 `app.js`。
2. **重新扫描/攻击**:
   - 对开启 SMB (445) 的目标进行攻击。
   - 对开启 WinRM (5985) 的目标进行攻击。
3. **查看结果**:
   - 攻击成功后，结果卡片下方应该会出现蓝色的 **Web Shell** 按钮。
   - 点击按钮，输入 `whoami` 或 `ipconfig`，应该能看到命令回显。

## ⚠️ 注意事项
- SMB Web Shell 使用 `impacket` 的 `psexec` 实现，可能会被某些杀软拦截。
- WinRM Web Shell 使用 `pywinrm` 实现，通常比较隐蔽。
- 确保后端服务已重启以应用 API 的更改（如果是开发模式通常会自动重启）。
