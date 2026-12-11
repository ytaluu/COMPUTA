#!/bin/bash
# Gera o VoltFlow.app (duplo clique, offline). Rode UMA vez: bash construir_mac.sh
# Precisa de Python 3.11+ com Tk (python.org) só para construir.
set -e
cd "$(dirname "$0")/flow-engenharia"
python3 -m pip install --upgrade pyinstaller
python3 -m PyInstaller --noconfirm --clean --onedir --windowed --name VoltFlow \
  --paths src --hidden-import voltflow.ui.hud --hidden-import tkinter run_voltflow.py
rm -rf "$HOME/Applications/VoltFlow.app"; mkdir -p "$HOME/Applications"
cp -R dist/VoltFlow.app "$HOME/Applications/VoltFlow.app"
xattr -dr com.apple.quarantine "$HOME/Applications/VoltFlow.app" 2>/dev/null || true
echo "Pronto: ~/Applications/VoltFlow.app (arraste para o Dock se quiser)."
