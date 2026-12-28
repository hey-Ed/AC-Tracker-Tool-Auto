@echo off
rem Classic version: a window that shows the tracker
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
%PY% -m pip install --quiet --disable-pip-version-check -r requirements.txt
start "" %PY%w classic.py
