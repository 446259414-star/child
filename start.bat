@echo off
chcp 65001 >nul
echo ========================================
echo     🚀 Trae Pet 启动器
echo ========================================
echo.
echo 正在启动桌面宠物...
python "%~dp0trae_pet.py"
if errorlevel 1 (
    echo.
    echo ❌ 启动失败!
    echo.
    echo 请确保已安装 Python 3.x
    echo 并将 Python 添加到系统 PATH
    echo.
    echo 或者直接双击 trae_pet.py 运行
    echo.
    pause
)
