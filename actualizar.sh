#!/bin/bash
set -e
TIMEFORMAT='%3U'

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$ROOT/env/bin/python"

if [ ! -x "$PYTHON" ]; then
  echo "No se encontró el entorno virtual en $ROOT/env"
  echo "Crealo con: python3 -m venv env && ./env/bin/python -m pip install -r requirements-manual.txt pillow"
  exit 1
fi

cd "$ROOT/mobile"
"$PYTHON" m_generar_clientes_jinja.py
"$PYTHON" m_generar_pendientes_jinja.py
"$PYTHON" m_generar_cada_cliente_jinja.py
"$PYTHON" m_generar_cada_cliente_deuda_jinja.py
"$PYTHON" m_generar_cheques_jinja.py
"$PYTHON" m_generar_precios_jinja.py
"$PYTHON" m_generar_notas_jinja.py

cd "$ROOT/web"
"$PYTHON" generar_web.py

cd "$ROOT"
git status
git add -A
git status

echo
read -r -p "¿Hacer commit y push? [s/N] " confirm
if [[ "$confirm" == "s" || "$confirm" == "S" ]]; then
  message="$(date)"
  git commit -m "$message"
  git push
else
  echo "Sin commit ni push."
fi
read -n1 -s -r -p $'Press any key to continue...\n' key
