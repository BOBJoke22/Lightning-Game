@echo off
title Lightning Game Launcher
cd /d "%~dp0"
echo Checking required libraries...
python -m pip install -q -r requirements.txt
echo Starting Lightning Game...
start "" pythonw main.py
exit
