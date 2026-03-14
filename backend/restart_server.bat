@echo off
echo ========================================
echo 重启服务器
echo ========================================
echo.

echo [1/3] 查找并停止旧服务器...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo 找到进程: %%a
    taskkill /PID %%a /F
)

echo.
echo [2/3] 等待端口释放...
timeout /t 2 /nobreak >nul

echo.
echo [3/3] 启动新服务器...
echo.
echo ========================================
echo 服务器启动中...
echo 按 Ctrl+C 可停止服务器
echo ========================================
echo.

python main.py
