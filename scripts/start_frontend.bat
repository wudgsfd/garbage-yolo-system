@echo off
chcp 65001 >nul
REM 启动前端 Vite 开发服务（端口 5173）
cd /d %~dp0..\frontend
if not exist node_modules (
    echo 首次运行，安装前端依赖 ...
    npm install
)
npm run dev
pause
