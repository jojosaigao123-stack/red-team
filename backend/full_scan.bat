@echo off
echo Starting full port scan...
D:\nmap\nmap.exe -p- -T4 --min-rate 1000 -oN scan_result.txt 10.129.98.72
echo Scan complete!
type scan_result.txt
