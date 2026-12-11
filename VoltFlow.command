#!/bin/bash
# VoltFlow - lançador para Mac (duplo clique)
cd "$(dirname "$0")/flow-engenharia" || exit 1
export PYTHONPATH=src
PORT=8765
URL="http://127.0.0.1:$PORT"

if command -v python3 >/dev/null 2>&1; then PY=python3; else
  echo "Python 3 não encontrado. Instale em https://www.python.org/downloads/ (versão 3.11 ou maior)."
  read -r -p "Pressione Enter para sair..."; exit 1
fi

abrir() {
  if [ -d "/Applications/Google Chrome.app" ]; then
    open -na "Google Chrome" --args --app="$URL"
  else
    open "$URL"
  fi
}

# Se o VoltFlow já estiver rodando, só abre a janela
if lsof -iTCP:$PORT -sTCP:LISTEN >/dev/null 2>&1; then
  abrir; exit 0
fi

echo "VoltFlow aberto. Para encerrar, feche esta janela (ou Ctrl+C)."
( sleep 2; abrir ) &
"$PY" -m voltflow web --no-browser --port $PORT
