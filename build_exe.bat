@echo off
chcp 65001 >nul
echo ========================================
echo 正在打包 data-mask Windows 桌面应用
echo ========================================

python -m pip install -r requirements.txt

if exist "app\assets\icon.ico" (
  python -m PyInstaller --noconfirm --clean --onefile --windowed --name data-mask --add-data "app\config\rules.json;app\config" --icon app\assets\icon.ico app\main.py
) else (
  echo 未找到 app\assets\icon.ico，使用无图标方式打包。
  python -m PyInstaller --noconfirm --clean --onefile --windowed --name data-mask --add-data "app\config\rules.json;app\config" app\main.py
)

echo.
echo 打包完成。
echo 生成文件位置：dist\data-mask.exe
pause
