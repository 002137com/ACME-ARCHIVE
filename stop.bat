@echo off
chcp 65001 >nul
echo Stopping whatever listens on port 5000 ...
for /f "tokens=5" %%P in ('netstat -ano ^| findstr /r /c:":5000 .*LISTENING"') do (
    echo   kill PID %%P
    taskkill /F /PID %%P >nul 2>&1
)
echo Done.
timeout /t 1 >nul
