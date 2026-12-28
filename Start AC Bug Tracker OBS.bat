@echo off
rem OBS version: runs in the background, the tracker is an OBS Browser source
cd /d "%~dp0"
set PY=python
where python >nul 2>nul || set PY=py
%PY% -m pip install --quiet --disable-pip-version-check -r requirements.txt
start "" %PY%w obs.py
