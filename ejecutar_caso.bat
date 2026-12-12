@echo off
rem Ejecuta el caso integrado del examen final. Ejemplos:
rem   ejecutar_caso.bat
rem   ejecutar_caso.bat --variante sin-pod --agente finanzas_operativas
chcp 65001 >nul
cd /d "%~dp0producto"
where py >nul 2>nul
if %errorlevel%==0 (py -3 -m sie caso %*) else (python -m sie caso %*)
pause
