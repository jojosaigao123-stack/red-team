@echo off
chcp 65001 >nul
echo ========================================
echo 验证主机扫描API
echo ========================================
echo.

echo [1/3] 测试host_scan_api.py...
python -c "from host_scan_api import register_host_scan_routes; print('OK')" 2>nul
if %errorlevel%==0 (
    echo OK - host_scan_api.py 可以导入
) else (
    echo FAIL - host_scan_api.py 导入失败
    pause
    exit /b 1
)

echo.
echo [2/3] 测试main.py语法...
python -m py_compile main.py 2>nul
if %errorlevel%==0 (
    echo OK - main.py 语法正确
) else (
    echo FAIL - main.py 有语法错误
    pause
    exit /b 1
)

echo.
echo [3/3] 测试API注册...
python host_scan_api.py 2>nul | findstr /C:"注册了" >nul
if %errorlevel%==0 (
    echo OK - API端点可以注册
) else (
    echo FAIL - API注册失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo 所有验证通过！
echo ========================================
echo.
echo 现在重启服务器:
echo   1. 停止当前服务器 (Ctrl+C)
echo   2. 运行: python main.py
echo   3. 刷新浏览器 (Ctrl+F5)
echo.
echo 或者运行: 强制重启.bat
echo ========================================
pause
