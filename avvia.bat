@echo off
rem Avvia il server del Gioco dell Oca di Ascoli su http://127.0.0.1:8080
cd /d "%~dp0"
python -m pip install -q -r requirements.txt
python server\server.py
pause
