@echo off
echo ========================================
echo HTB主机扫描器 - 完整测试
echo ========================================
echo.

echo [1/4] 验证nmap安装...
nmap --version
if %errorlevel% neq 0 (
    echo [错误] nmap未找到！请确保nmap已安装并添加到PATH
    pause
    exit /b 1
)
echo [成功] nmap已安装
echo.

echo [2/4] 验证Python环境...
python --version
if %errorlevel% neq 0 (
    echo [错误] Python未找到！
    pause
    exit /b 1
)
echo [成功] Python已安装
echo.

echo [3/4] 测试主机扫描器模块导入...
python -c "from host_scanner import get_orchestrator, ScanConfig, ScanMode; print('[成功] 主机扫描器模块导入成功')"
if %errorlevel% neq 0 (
    echo [错误] 主机扫描器模块导入失败！
    pause
    exit /b 1
)
echo.

echo [4/4] 运行完整扫描测试（扫描本地主机）...
echo 这可能需要30-60秒...
echo.
python test_host_scanner.py 127.0.0.1

echo.
echo ========================================
echo 测试完成！
echo ========================================
echo.
echo 如果测试成功，你可以：
echo 1. 运行 python main.py 启动Web界面
echo 2. 访问 http://localhost:8000
echo 3. 点击"主机扫描"模式开始扫描
echo.
pause
