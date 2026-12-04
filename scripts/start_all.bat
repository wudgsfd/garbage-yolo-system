@echo off
chcp 65001 >nul
REM 一键同时启动后端与前端（分别新开窗口）
start "后端 Flask :5000" cmd /k "%~dp0start_backend.bat"
timeout /t 3 >nul
start "前端 Vite :5173" cmd /k "%~dp0start_frontend.bat"
echo 前后端正在启动，前端浏览器将自动打开 http://127.0.0.1:5173
