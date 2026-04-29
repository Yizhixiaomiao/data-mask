@echo off
chcp 65001 >nul
echo ========================================
echo 正在打包 data-mask Windows 桌面应用
echo ========================================

python -m pip install -r requirements.txt

set PYI_ARGS=--noconfirm --clean --onefile --windowed --optimize 2 --name data-mask --add-data "app\config\rules.json;app\config" --exclude-module tkinter --exclude-module unittest --exclude-module test --exclude-module pydoc --exclude-module pdb --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module PySide2 --exclude-module matplotlib --exclude-module numpy --exclude-module pandas --exclude-module scipy --exclude-module torch --exclude-module IPython

if exist "app\assets\icon.ico" (
  python -m PyInstaller %PYI_ARGS% --icon app\assets\icon.ico app\main.py
) else (
  echo 未找到 app\assets\icon.ico，使用无图标方式打包。
  python -m PyInstaller %PYI_ARGS% app\main.py
)

echo.
echo 打包完成。
echo 生成文件位置：dist\data-mask.exe
pause
