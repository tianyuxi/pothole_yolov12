@echo off
REM ==========================================================
REM  一键安装依赖 (Windows)
REM ==========================================================
chcp 65001 > nul
cd /d "%~dp0"

echo ==========================================================
echo   安装项目依赖
echo ==========================================================
echo.

if not exist "venv" (
    echo [1/3] 创建虚拟环境 venv ...
    python -m venv venv
)

echo [2/3] 升级 pip ...
venv\Scripts\python.exe -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo [3/3] 安装依赖库 (torch CPU 版) ...
venv\Scripts\python.exe -m pip install torch torchvision torchaudio -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo 安装完成！运行 run.bat 启动系统。
pause
