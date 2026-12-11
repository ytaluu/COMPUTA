@echo off
cd /d "%~dp0flow-engenharia"
set "PYTHONPATH=src"
set "PY=python"
where python >nul 2>nul || set "PY=py"
echo VoltFlow aberto. Para encerrar, feche esta janela.
start "" /b cmd /c "ping -n 4 127.0.0.1 >nul & start msedge --app=http://127.0.0.1:8765"
%PY% -m voltflow web --no-browser
pause
