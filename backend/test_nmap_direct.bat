@echo off
echo Testing nmap...
nmap --version
if %errorlevel% equ 0 (
    echo [SUCCESS] nmap works!
) else (
    echo [FAILED] nmap not found
)
