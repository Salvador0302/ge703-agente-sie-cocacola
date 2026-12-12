@echo off
rem Reinicia la tienda: respalda datos\portal_sie.sqlite3 y la vuelve a crear (cuentas de prueba, sin pedidos).
rem Cierre antes la app (ventana de abrir_app.bat).
chcp 65001 >nul
cd /d "%~dp0producto"
where py >nul 2>nul
if %errorlevel%==0 (py -3 -m sie portal --reiniciar) else (python -m sie portal --reiniciar)
pause
