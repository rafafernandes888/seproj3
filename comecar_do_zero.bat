@echo off
REM Apaga a base de dados. Na próxima vez que a app arrancar fica só o administrador (U001 / admin).
cd /d "%~dp0"
del /q bd\helpdesk.db 2>nul
echo Base de dados apagada. Arranque a app e entre com U001 / admin.
pause
