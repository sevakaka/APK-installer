@echo off
cd /d "%~dp0"
set "SRC="
for %%f in (*Installer*.py) do set "SRC=%%f"
if not defined SRC (
  echo ERROR: no *Installer*.py file found in this folder:
  echo %cd%
  echo Put the .py file next to build_exe.bat and run again.
  pause
  exit /b 1
)
echo Building from: %SRC%
python -m pip install --upgrade pyinstaller
python -m PyInstaller --onefile --windowed --name APK_Installer "%SRC%"
if exist "dist\APK_Installer.exe" (
  echo.
  echo DONE: dist\APK_Installer.exe
) else (
  echo BUILD FAILED, see messages above.
)
pause
