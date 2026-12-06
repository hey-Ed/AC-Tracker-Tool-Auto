@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
echo Installation des outils (premiere fois seulement)...
%PY% -m pip install --quiet --disable-pip-version-check -r requirements.txt pyinstaller
echo.
echo Creation de l'application, patiente une ou deux minutes...
%PY% -m PyInstaller --noconfirm --clean --windowed --name "AC Bug Tracker" --icon icon.ico ^
  --add-data "tracker;tracker" --add-data "ui;ui" --add-data "packs;packs" ^
  --collect-all webview --collect-submodules websockets --hidden-import pygrabber.dshow_graph --hidden-import clr --hidden-import pystray._win32 ^
  app.py
echo.
if exist "dist\AC Bug Tracker\AC Bug Tracker.exe" (
  echo Termine ! Ton application est dans : dist\AC Bug Tracker\AC Bug Tracker.exe
  echo Tu peux deplacer tout le dossier "dist\AC Bug Tracker" ou tu veux.
) else (
  echo La creation a echoue. Envoie-moi le texte ci-dessus.
)
pause
