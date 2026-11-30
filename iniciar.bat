@echo off
title HelpDesk
cd /d "%~dp0"
REM Só instala o Flask se ainda não estiver instalado
python -c "import flask" 2>nul || python -m pip install -q -r requirements.txt
python app.py
