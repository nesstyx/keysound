@echo off
cd /d "%~dp0"
python -m pip install --quiet pynput pygame-ce
if errorlevel 1 goto end
python keysound.py
:end
pause