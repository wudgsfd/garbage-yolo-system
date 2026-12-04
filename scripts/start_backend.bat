@echo off
chcp 65001 >nul
REM 启动后端 Flask 服务（端口 5000）
cd /d %~dp0..\backend
if exist venv\Scripts\activate.bat call venv\Scripts\activate.bat
python run.py
pause
