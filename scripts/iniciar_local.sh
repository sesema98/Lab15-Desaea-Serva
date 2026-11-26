#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export Jwt__Clave="${Jwt__Clave:-$(openssl rand -hex 32)}"
export Jwt__Minutos=30
export Jwt__Emisor=ObservatoriosApi
export Jwt__Audiencia=ObservatoriosApi.Clientes
export UseInMemoryDatabase=true
export DisableHttpsRedirection=true
export ASPNETCORE_ENVIRONMENT=Development
mkdir -p artifacts
# Una clave compartida existe solo en el entorno de estos procesos.
pids=()
cleanup() { for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done; }
trap cleanup EXIT INT TERM
dotnet build ObservatoriosApi.slnx
for entry in 'ObservatoriosApi.Api:5087' 'TelescopiosApi:5056' 'GatewayApi:5100'; do
 project="${entry%:*}"; port="${entry#*:}"
 dotnet run --no-build --no-launch-profile --project "$project" --urls "http://localhost:$port" >"artifacts/$project.log" 2>&1 &
 pids+=("$!")
 echo "$project -> http://localhost:$port (PID $!)"
done
echo 'Cliente: http://localhost:5100/gateway/observatorios'
echo 'Logs en artifacts/. Ctrl+C detiene los tres servicios.'
wait
