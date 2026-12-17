@echo off
REM ==========================================================
REM  YOLOv12 道路坑洼识别检测系统 —— 一键启动
REM ==========================================================
chcp 65001 > nul
cd /d "%~dp0"

echo ==========================================================
echo   基于深度学习 YOLOv12 的道路坑洼识别检测系统
echo ==========================================================
echo.

REM 优先使用项目内虚拟环境
if exist "venv\Scripts\python.exe" (
    echo [1/2] 使用虚拟环境 venv ...
    venv\Scripts\python.exe main.py
) else (
    echo [1/2] 未找到 venv，使用系统 Python ...
    echo       建议先执行: pip install -r requirements.txt
    echo.
    python main.py
)

echo.
echo [2/2] 程序已退出。
pause
