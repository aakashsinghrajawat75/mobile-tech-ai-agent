@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
python manager.py
start http://127.0.0.1:8000
python -m http.server 8000 --bind 127.0.0.1 -d docs
pause
