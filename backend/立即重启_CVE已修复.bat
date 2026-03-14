@echo off
chcp 65001 >nul
color 0A
cls

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║        🔥 CVE扫描功能已修复 - 立即重启服务器               ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo 修复内容:
echo   ✅ 实现了CVE扫描逻辑（之前是TODO占位符）
echo   ✅ 添加了CVE数据到API响应
echo   ✅ 前端可以显示CVE漏洞
echo.
echo ════════════════════════════════════════════════════════════
echo.

echo [1/3] 停止旧服务器...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul
echo       ✅ 完成
echo.

echo [2/3] 启动新服务器...
start "Web Scanner - CVE扫描已启用" cmd /k "color 0A && python main.py"
timeout /t 5 /nobreak >nul
echo       ✅ 完成
echo.

echo [3/3] 测试API...
timeout /t 3 /nobreak >nul
curl -s http://localhost:8000/api/host-scan/1/status >nul 2>&1
if errorlevel 1 (
    echo       ⚠️  API可能还未就绪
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
echo ║  1. 浏览器按 Ctrl+F5 强制刷新                              ║
echo ║  2. 切换到"主机扫描"模式                                    ║
echo ║  3. 勾选"CVE漏洞扫描 (Phase 2)"                            ║
echo ║  4. 输入目标并开始扫描                                      ║
echo ║  5. 扫描完成后查看"漏洞"标签页                              ║
echo ║                                                            ║
echo ║  💡 提示:                                                  ║
echo ║  - 本地Windows 10可能没有CVE（已打补丁）                   ║
echo ║  - 建议扫描HTB靶机测试CVE功能                              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo.

pause
