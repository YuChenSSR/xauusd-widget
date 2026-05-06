@echo off
REM ============================================================
REM  XAUUSD 桌面浮窗 - Windows 一键打包脚本
REM  双击本文件即可在 dist\XAUUSD.exe 生成单文件可执行程序
REM  前置条件：已安装 Python 3.8+ (安装时勾选 Add to PATH)
REM ============================================================

setlocal
cd /d "%~dp0"

echo.
echo [1/3] Checking Python ...
python --version
if errorlevel 1 (
    echo.
    echo [ERROR] Python not found. Please install from https://www.python.org/downloads/
    echo         and check "Add python.exe to PATH" during installation.
    pause
    exit /b 1
)

echo.
echo [2/3] Installing PyInstaller ...
python -m pip install --upgrade pip >nul
python -m pip install pyinstaller

echo.
echo [3/3] Building XAUUSD.exe ...
python -m PyInstaller ^
    --noconfirm ^
    --onefile ^
    --noconsole ^
    --name XAUUSD ^
    --icon AppIcon.ico ^
    xauusd_widget.py

echo.
if exist "dist\XAUUSD.exe" (
    echo ============================================================
    echo  Build OK!  ->  %cd%\dist\XAUUSD.exe
    echo  双击 dist\XAUUSD.exe 即可运行
    echo ============================================================
) else (
    echo [ERROR] Build failed.
)
pause
