@echo off
chcp 65001 >nul
REM 一键初始化后端环境：创建虚拟环境、安装依赖、初始化数据库与种子数据
cd /d %~dp0..\backend

echo [1/3] 创建 Python 虚拟环境 venv ...
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat

echo [2/3] 安装后端依赖 ...
pip install -r requirements.txt

echo [3/3] 初始化数据库（四分类字典 / 演示账号 / 知识文章 / 300+ 识别记录）...
python scripts\init_db.py

echo.
echo 环境初始化完成！可运行 start_all.bat 启动前后端。
pause
