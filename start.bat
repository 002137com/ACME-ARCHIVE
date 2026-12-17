@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Acme Archive - local CTF challenge
echo ============================================
echo.
echo  Local : http://127.0.0.1:5000
echo  LAN   : http://192.168.80.221:5000
echo.
echo  Ctrl+C to stop the server.
echo.
python app.py 5000
echo.
echo [server exited] press any key to close
pause >nul
