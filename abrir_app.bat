@echo off
rem Abre la app web del Agente SIE en el navegador (http://127.0.0.1:8765).
chcp 65001 >nul
cd /d "%~dp0producto"
where py >nul 2>nul
if %errorlevel%==0 (py -3 -m sie web) else (python -m sie web)
pause
