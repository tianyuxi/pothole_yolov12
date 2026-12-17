@echo off
REM ==========================================================
REM  打包为 exe (PyInstaller onedir 模式)
REM  产物: dist\PotholeDetection\PotholeDetection.exe
REM ==========================================================
chcp 65001 > nul
cd /d "%~dp0"

echo ==========================================================
echo   打包 YOLOv12 道路坑洼识别检测系统
echo ==========================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo [ERROR] 未找到虚拟环境 venv，请先运行 setup.bat
    pause
    exit /b 1
)

echo [1/3] 确认 PyInstaller 已安装 ...
"venv\Scripts\python.exe" -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo       正在安装 PyInstaller ...
    "venv\Scripts\python.exe" -m pip install pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo [2/3] 清理旧构建并打包（首次约需 3-5 分钟）...
"venv\Scripts\python.exe" -m PyInstaller build.spec --noconfirm --clean
if errorlevel 1 (
    echo [ERROR] 打包失败，请查看上方日志。
    pause
    exit /b 1
)

echo [3/3] 完成！
echo.
echo   可执行文件: dist\PotholeDetection\PotholeDetection.exe
echo   整个 dist\PotholeDetection 文件夹需一起分发。
echo   运行后账户与结果保存在 exe 同级的 data\ 目录。
echo.
pause
