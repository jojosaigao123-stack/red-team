# 刷新环境变量
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "测试 nmap" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "当前PATH包含的nmap路径:" -ForegroundColor Yellow
$env:Path -split ';' | Where-Object { $_ -like '*nmap*' }
Write-Host ""

Write-Host "测试 nmap 命令..." -ForegroundColor Yellow
try {
    $nmapVersion = & nmap --version 2>&1
    Write-Host $nmapVersion -ForegroundColor Green
    Write-Host ""
    Write-Host "[成功] nmap 可用！" -ForegroundColor Green
    exit 0
} catch {
    Write-Host "[失败] nmap 不可用: $_" -ForegroundColor Red
    exit 1
}
