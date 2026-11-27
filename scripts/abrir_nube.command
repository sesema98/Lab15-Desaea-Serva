#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo 'Pruebas HTTPS en nube del laboratorio 15'
echo 'Mantén esta ventana abierta mientras grabas.'
echo 'Abre http://localhost:8768 en Chrome.'
python3 scripts/cliente_nube.py
