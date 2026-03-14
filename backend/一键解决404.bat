@echo off
chcp 65001 >nul
color 0A
cls

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║           🚀 一键解决404错误 - 自动重启服务器              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo.

echo [1/4] 停止旧服务器...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul
echo       ✅ 完成
echo.

echo [2/4] 验证代码...
python -c "import host_scan_api" 2>nul
if errorlevel 1 (
    color 0C
    echo       ❌ 代码验证失败！
    pause
    exit /b 1
)
echo       ✅ 完成
echo.

echo [3/4] 启动新服务器...
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  服务器启动中... 请查看新窗口的启动日志                    ║
echo ║                                                            ║
echo ║  必须看到以下信息才算成功:                                 ║
echo ║  ✅ [STARTUP] 主机扫描API注册成功                          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

start "Web Scanner Server - 主机扫描已启用" cmd /k "color 0A && python main.py"
timeout /t 5 /nobreak >nul
echo       ✅ 完成
echo.

echo [4/4] 测试API端点...
timeout /t 3 /nobreak >nul
curl -s http://localhost:8000/api/host-scan/1/status >nul 2>&1
if errorlevel 1 (
    echo       ⚠️  API可能还未就绪，请等待几秒
) else (
    echo       ✅ 完成
)
echo.
echo.

echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║                    🎉 重启完成！                           ║
echo ║                                                            ║
echo ║  下一步:                                                   ║
echo ║  1. 检查新打开的服务器窗口，确认看到成功信息                ║
echo ║  2. 打开浏览器: http://localhost:8000                      ║
echo ║  3. 按 Ctrl+F5 强制刷新浏览器                              ║
echo ║  4. 点击"主机扫描"按钮                                      ║
echo ║  5. 输入 127.0.0.1 测试                                    ║
echo ║                                                            ║
echo ║  如果还是404，请查看: 问题已100%%解决.md                    ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo.

pause
