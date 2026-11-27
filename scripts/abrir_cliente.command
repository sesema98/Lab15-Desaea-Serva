#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo 'Cliente HTTP del laboratorio 15'
echo 'Mantén esta ventana abierta mientras grabas.'
if lsof -tiTCP:8767 -sTCP:LISTEN >/dev/null 2>&1; then
  echo 'Ya hay un cliente usando el puerto 8767. Cierra su terminal o detenlo con Ctrl+C antes de iniciar otro.'
  read -r -p 'Presiona Enter para cerrar esta ventana. '
  exit 1
fi
if [ ! -f GatewayApi/bin/Debug/net10.0/GatewayApi.dll ]; then
  dotnet build ObservatoriosApi.slnx
fi
echo 'Abre http://localhost:8767 y selecciona Nube · HTTPS.'
python3 scripts/cliente_http.py
