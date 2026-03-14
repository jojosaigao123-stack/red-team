@echo off
chcp 65001 >nul
echo ========================================
echo 完整验证和重启服务器
echo ========================================
echo.

echo [步骤1] 检查代码完整性...
python -c "import host_scan_api; print('[OK] host_scan_api.py 可以导入')" 2>nul
if errorlevel 1 (
    echo [ERROR] host_scan_api.py 导入失败！
    pause
    exit /b 1
)

python -c "import ast; ast.parse(open('main.py', encoding='utf-8').read()); print('[OK] main.py 语法正确')" 2>nul
if errorlevel 1 (
    echo [ERROR] main.py 语法错误！
    pause
    exit /b 1
)

echo.
echo [步骤2] 测试API端点注册...
python host_scan_api.py >nul 2>&1
if errorlevel 1 (
    echo [ERROR] API端点注册测试失败！
    pause
    exit /b 1
) else (
    echo [OK] API端点注册测试通过
)

echo.
echo [步骤3] 停止旧服务器...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul
echo [OK] 旧服务器已停止

echo.
echo [步骤4] 启动新服务器...
echo.
echo ========================================
echo 服务器启动日志 (查找以下信息):
echo   ✅ [STARTUP] 注册主机扫描API...
echo   [DEBUG] 开始注册主机扫描API端点...
echo   [SUCCESS] 主机扫描API端点已注册
echo   ✅ [STARTUP] 主机扫描API注册成功
echo ========================================
echo.

start "Web Scanner Server" cmd /k "python main.py"

echo.
echo [步骤5] 等待服务器启动...
timeout /t 5 /nobreak >nul

echo.
echo [步骤6] 测试API端点...
curl -s http://localhost:8000/api/host-scan/1/status >nul 2>&1
if errorlevel 1 (
    echo [WARNING] API端点可能还未就绪，请检查服务器日志
) else (
    echo [OK] API端点响应正常
)

echo.
echo ========================================
echo 验证完成！
echo ========================================
echo.
echo 下一步操作:
echo 1. 检查新打开的服务器窗口，确认看到成功信息
echo 2. 打开浏览器访问: http://localhost:8000
echo 3. 按 Ctrl+F5 强制刷新浏览器
echo 4. 切换到"主机扫描"模式测试
echo.
pause
