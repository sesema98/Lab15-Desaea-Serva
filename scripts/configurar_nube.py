#!/usr/bin/env python3
"""Genera ocelot.json con hosts HTTPS reales y una tabla para el informe."""
import argparse, json
from pathlib import Path
from urllib.parse import urlparse
p=argparse.ArgumentParser()
p.add_argument('--api',required=True)
p.add_argument('--telescopios',required=True)
p.add_argument('--gateway',required=True)
a=p.parse_args()
def validar(url):
 u=urlparse(url)
 if u.scheme!='https' or not u.hostname or u.path not in ('','/') or u.query or u.fragment or u.username:
  p.error('Usa URLs HTTPS públicas sin ruta, credenciales, query ni fragmento.')
 if u.hostname in ('localhost','127.0.0.1'):
  p.error('La configuración publicada requiere hosts públicos.')
 return u
api,tel,gateway=map(validar,[a.api,a.telescopios,a.gateway])
r=Path(__file__).resolve().parents[1]
config=json.loads((r/'GatewayApi/ocelot.json').read_text())
for route in config['Routes']:
 u=tel if route['UpstreamPathTemplate'].startswith('/gateway/telescopios') else api
 route['DownstreamScheme']='https'
 route['DownstreamHostAndPorts']=[{'Host':u.hostname,'Port':u.port or 443}]
config['GlobalConfiguration']['BaseUrl']=a.gateway.rstrip('/')
(r/'GatewayApi/ocelot.json').write_text(json.dumps(config,indent=2)+'\n')
rows=['# Rutas publicadas','', '| Upstream | Métodos | Downstream | Token |','|---|---|---|---|']
for route in config['Routes']:
 h=route['DownstreamHostAndPorts'][0]
 rows.append(f"| {a.gateway.rstrip('/')}{route['UpstreamPathTemplate']} | {', '.join(route['UpstreamHttpMethod'])} | https://{h['Host']}:{h['Port']}{route['DownstreamPathTemplate']} | {'Sí' if 'AuthenticationOptions' in route else 'No'} |")
(r/'docs/RUTAS_PUBLICADAS.md').write_text('\n'.join(rows)+'\n')
print('Actualizados GatewayApi/ocelot.json y docs/RUTAS_PUBLICADAS.md')
