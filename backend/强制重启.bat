@echo off
chcp 65001 >nul
echo ========================================
echo 强制重启服务器
echo ========================================
echo.

echo [1/4] 停止所有Python进程...
taskkill /F /IM python.exe 2>nul
if %errorlevel%==0 (
    echo OK - Python进程已停止
) else (
    echo OK - 没有运行的Python进程
)

echo.
echo [2/4] 等待端口释放...
timeout /t 3 /nobreak >nul
echo OK

echo.
echo [3/4] 测试服务器配置...
python quick_test_server.py
if %errorlevel% neq 0 (
    echo.
    echo FAIL - 服务器配置测试失败
    echo 请检查错误信息
    pause
    exit /b 1
)

echo.
echo [4/4] 启动服务器...
echo.
echo ========================================
echo 服务器启动中...
echo 浏览器访问: http://localhost:8000
echo 按 Ctrl+C 可停止服务器
echo ========================================
echo.

python main.py
