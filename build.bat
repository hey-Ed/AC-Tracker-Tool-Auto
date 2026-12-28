@echo off
rem Builds both versions into the "dist" folder (Windows only)
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
echo Installing build tools...
%PY% -m pip install --quiet --disable-pip-version-check -r requirements.txt pyinstaller
call :build "AC Bug Tracker" classic.py
call :build "AC Bug Tracker OBS" obs.py
echo.
echo Done. Apps are in the "dist" folder.
pause
exit /b

:build
%PY% -m PyInstaller --noconfirm --clean --windowed --name %1 --icon icon.ico ^
  --add-data "tracker;tracker" --add-data "ui;ui" --add-data "references;references" ^
  --collect-all webview --collect-submodules websockets ^
  --hidden-import pygrabber.dshow_graph --hidden-import clr --hidden-import pystray._win32 ^
  %2
xcopy /E /I /Y /Q tracker "dist\%~1\tracker" >nul
exit /b
