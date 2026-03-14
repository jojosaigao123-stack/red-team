@echo off
echo ========================================
echo 测试 nmap 安装
echo ========================================
echo.

echo 正在检查 nmap...
nmap --version
if %errorlevel% neq 0 (
    echo.
    echo [错误] nmap 未找到！
    echo.
    echo 可能的原因：
    echo 1. nmap 未安装
    echo 2. nmap 未添加到 PATH
    echo 3. 需要重启电脑
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo [成功] nmap 已正确安装！
echo ========================================
echo.
echo 现在可以运行完整测试：
echo   test_nmap_and_scanner.bat
echo.
pause
