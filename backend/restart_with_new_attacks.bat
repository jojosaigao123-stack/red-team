@echo off
echo ============================================================
echo 重启服务器 - 加载新的攻击功能
echo ============================================================
echo.
echo 新增功能:
echo   - SSH攻击 (端口22) - paramiko
echo   - SMB攻击 (端口445) - impacket
echo   - WinRM攻击 (端口5985) - pywinrm
echo.
echo ============================================================
echo.

echo [1/3] 停止现有服务器...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul

echo [2/3] 清理缓存...
if exist __pycache__ rmdir /s /q __pycache__
if exist *.pyc del /q *.pyc

echo [3/3] 启动服务器...
echo.
echo ============================================================
echo 服务器启动中...
echo ============================================================
echo.
echo 可用的攻击API:
echo   - POST /api/telnet/exploit    (端口23)
echo   - POST /api/ftp/exploit       (端口21)
echo   - POST /api/ssh/exploit       (端口22) [NEW]
echo   - POST /api/windows/smb/exploit    (端口445) [NEW]
echo   - POST /api/windows/winrm/exploit  (端口5985) [NEW]
echo   - POST /api/windows/rdp/exploit    (端口3389)
echo.
echo ============================================================
echo.

python main.py

pause
