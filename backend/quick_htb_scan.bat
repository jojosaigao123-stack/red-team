@echo off
echo ================================================================================
echo HTB快速扫描: 10.129.98.72
echo ================================================================================
echo.

echo [1] 测试连接...
ping -n 2 10.129.98.72
echo.

echo [2] 扫描常见端口...
echo 测试端口 80 (HTTP)...
powershell -Command "Test-NetConnection -ComputerName 10.129.98.72 -Port 80 -InformationLevel Quiet"

echo 测试端口 22 (SSH)...
powershell -Command "Test-NetConnection -ComputerName 10.129.98.72 -Port 22 -InformationLevel Quiet"

echo 测试端口 443 (HTTPS)...
powershell -Command "Test-NetConnection -ComputerName 10.129.98.72 -Port 443 -InformationLevel Quiet"

echo 测试端口 21 (FTP)...
powershell -Command "Test-NetConnection -ComputerName 10.129.98.72 -Port 21 -InformationLevel Quiet"

echo 测试端口 3389 (RDP)...
powershell -Command "Test-NetConnection -ComputerName 10.129.98.72 -Port 3389 -InformationLevel Quiet"

echo.
echo ================================================================================
echo 扫描完成
echo ================================================================================
echo.
echo 建议: 安装nmap进行完整扫描
echo   下载: https://nmap.org/download.html
echo   命令: nmap -sV -sC 10.129.98.72
pause
