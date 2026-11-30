@echo off
setlocal
cd /d "%~dp0"
py -3.12 -m venv .build-env || exit /b 1
".build-env\Scripts\python.exe" -m pip install -r requirements-build.txt || exit /b 1
".build-env\Scripts\python.exe" -m PyInstaller --clean --noconfirm --onefile --windowed --noupx --name ClickAutomatorPro --version-file version_info.txt --icon app_icon.ico --add-data "app_icon.ico;." main.py
exit /b %errorlevel%
