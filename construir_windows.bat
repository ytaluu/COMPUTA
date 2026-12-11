@echo off
REM Gera o VoltFlow.exe (app de duplo clique, offline). Rode UMA vez; precisa de Python 3.11+ so para construir.
cd /d "%~dp0flow-engenharia"
set "PY=python"
where python >nul 2>nul || set "PY=py"
%PY% -m pip install --upgrade pyinstaller || goto :erro
%PY% -m PyInstaller --noconfirm --clean --onefile --windowed --name VoltFlow ^
  --paths src --hidden-import voltflow.ui.hud --hidden-import tkinter run_voltflow.py || goto :erro
copy /y dist\VoltFlow.exe "%USERPROFILE%\Desktop\VoltFlow.exe" >nul
echo.
echo Pronto: VoltFlow.exe na sua Area de Trabalho. Pode apagar esta pasta de codigo se quiser.
pause
exit /b 0
:erro
echo Falhou. Confira se o Python 3.11+ esta instalado.
pause
exit /b 1
