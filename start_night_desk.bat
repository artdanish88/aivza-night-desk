@echo off
rem Change 07:00 to the time you want your brief
cd /d "%~dp0"
py server.py --phone --now --at 07:00
pause
