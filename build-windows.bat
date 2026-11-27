@echo off
setlocal
cd /d "%~dp0"

echo Checking for 64-bit Python 3.8...
py -3.8-64 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if errorlevel 1 (
    echo Python 3.8 64-bit was not found. Install it with the Python launcher enabled.
    goto :error
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating the build environment...
    py -3.8-64 -m venv .venv
    if errorlevel 1 goto :error
)

.venv\Scripts\python.exe -c "import sys, struct; assert sys.version_info[:2] == (3, 8) and struct.calcsize('P') == 8" >nul 2>&1
if errorlevel 1 (
    echo The existing .venv is not using 64-bit Python 3.8.
    echo Rename or remove .venv and run this script again.
    goto :error
)

echo Installing build dependencies...
.venv\Scripts\python.exe -m pip install -r requirements.txt "pyinstaller==5.13.2"
if errorlevel 1 goto :error

echo Building logbook.exe...
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed logbook.py
if errorlevel 1 goto :error

echo Building logbook_agent.exe...
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed logbook_agent.py
if errorlevel 1 goto :error

echo Building installer...
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name LogBook-Setup --add-data "dist\logbook.exe;." --add-data "dist\logbook_agent.exe;." install_windows.py
if errorlevel 1 goto :error

echo.
echo Build complete. Run dist\LogBook-Setup.exe to install.
pause
exit /b 0

:error
echo.
echo Build failed. See the message above for details.
pause
exit /b 1
