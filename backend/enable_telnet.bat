@echo off
echo ============================================================
echo 启用Windows Telnet客户端
echo ============================================================
echo.
echo 正在启用Telnet客户端...
echo.

dism /online /Enable-Feature /FeatureName:TelnetClient

echo.
echo ============================================================
echo 完成！
echo ============================================================
echo.
echo 现在可以使用telnet命令了
echo.
pause
