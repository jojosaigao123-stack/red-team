# 检查管理员权限
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "============================================================" -ForegroundColor Red
    Write-Host "错误: 需要管理员权限!" -ForegroundColor Red
    Write-Host "============================================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "请右键点击此脚本，选择 '以管理员身份运行'" -ForegroundColor Yellow
    Write-Host ""
    pause
    exit 1
}

Write-Host "============================================================" -ForegroundColor Green
Write-Host "安装Windows Telnet客户端" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""

Write-Host "[*] 正在安装Telnet客户端..." -ForegroundColor Cyan

try {
    # 使用DISM安装Telnet
    $result = dism /online /Enable-Feature /FeatureName:TelnetClient /NoRestart
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "============================================================" -ForegroundColor Green
        Write-Host "[+] Telnet客户端安装成功!" -ForegroundColor Green
        Write-Host "============================================================" -ForegroundColor Green
        Write-Host ""
        Write-Host "现在可以使用telnet命令了" -ForegroundColor Green
        Write-Host ""
        Write-Host "测试命令:" -ForegroundColor Yellow
        Write-Host "  telnet 10.129.98.72 23" -ForegroundColor White
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "============================================================" -ForegroundColor Red
        Write-Host "[-] 安装失败" -ForegroundColor Red
        Write-Host "============================================================" -ForegroundColor Red
        Write-Host ""
        Write-Host "错误代码: $LASTEXITCODE" -ForegroundColor Red
    }
} catch {
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Red
    Write-Host "[-] 安装出错: $_" -ForegroundColor Red
    Write-Host "============================================================" -ForegroundColor Red
}

Write-Host ""
pause
