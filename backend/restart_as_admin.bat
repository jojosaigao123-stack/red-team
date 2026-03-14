@echo off
echo ========================================
echo 以管理员权限重启服务器
echo ========================================
echo.

REM 检查是否以管理员权限运行
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] 已以管理员权限运行
    echo.
) else (
    echo [ERROR] 需要管理员权限!
    echo.
    echo 请右键此文件，选择"以管理员身份运行"
    echo.
    pause
    exit /b 1
)

echo 正在停止现有服务器...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *main.py*" 2>nul
timeout /t 2 /nobreak >nul

echo.
echo 正在启动服务器 (管理员模式)...
echo.
echo 提示: 使用 -sS (SYN扫描) 需要管理员权限
echo       这样可以减少端口扫描误报
echo.

cd /d "%~dp0"
start "Red Team Scanner (Admin)" python main.py

echo.
echo ========================================
echo 服务器已启动!
echo ========================================
echo.
echo 访问: http://localhost:3000
echo.
echo 按任意键关闭此窗口...
pause >nul
