@echo off
chcp 65001 >nul
cd /d "%~dp0"

if "%~1"=="" (
    echo Glisse ta video sur ce fichier .bat pour lancer l'extraction.
    pause
    exit /b
)

set PY=python
where python >nul 2>nul || set PY=py
%PY% --version >nul 2>nul || (
    echo Python est introuvable. Installe-le depuis https://www.python.org/downloads/
    echo en cochant "Add python.exe to PATH", puis relance.
    pause
    exit /b
)

echo Installation des composants necessaires (premiere fois seulement)...
%PY% -m pip install --quiet --disable-pip-version-check opencv-python numpy
echo.
%PY% extract_catches.py "%~1"
echo.
pause
