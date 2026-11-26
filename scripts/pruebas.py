#!/usr/bin/env python3
"""Pruebas reales HTTP. Usa solamente el gateway salvo la comprobación directa requerida."""
import argparse, json, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
p=argparse.ArgumentParser()
p.add_argument('--gateway',default='http://localhost:5100')
p.add_argument('--servicio2',default='http://localhost:5056')
p.add_argument('--servicio2-detenido',action='store_true')
a=p.parse_args()
base=a.gateway.rstrip('/')+'/gateway'
def request(method,path,body=None,token=None,expected=200,direct=False):
 headers={'Content-Type':'application/json'}
 if token: headers['Authorization']='Bearer '+token
 req=Request((a.servicio2.rstrip('/') if direct else base)+path,
  data=json.dumps(body).encode() if body is not None else None,headers=headers,method=method)
 try:
  with urlopen(req,timeout=150) as res: code,data=res.status,res.read()
 except HTTPError as e: code,data=e.code,e.read()
 print(f'{method} {path}: {code} (esperado {expected})')
 assert code==expected, f'{code}: {data.decode()}'
 return json.loads(data) if data else None
def login(correo):
 return request('POST','/auth/login',{'correo':correo,'clave':'Visita123!'})['token']
visitante=login('visitante@observatorios.test')
if a.servicio2_detenido:
 request('GET','/telescopios',token=visitante,expected=502)
 request('GET','/observatorios')
 print('Caída aislada verificada: observatorios sigue disponible.')
 raise SystemExit()
coordinador=login('coordinador@observatorios.test')
request('GET','/observatorios')
request('GET','/observatorios/2147483647',expected=404)
request('GET','/telescopios',expected=401)
request('GET','/telescopios',token='token-invalido',expected=401)
request('GET','/telescopios',token=visitante)
request('GET','/telescopios/1',token=visitante)
request('GET','/telescopios/2147483647',token=visitante,expected=404)
request('GET','/auth/perfil',token=visitante)
request('GET','/reservasobservacion',expected=401)
request('GET','/reservasobservacion',token=visitante)
request('GET','/observatorios/1/reservas',token=visitante,expected=403)
request('GET','/api/telescopios',expected=401,direct=True)
body={'nombre':'Prueba Lab15 '+str(time.time_ns()),'ciudad':'Huancayo','capacidad':20,'activo':True}
request('POST','/observatorios',body,expected=401)
request('POST','/observatorios',body,visitante,expected=403)
creado=request('POST','/observatorios',body,coordinador,expected=201)
try:
 request('GET','/observatorios/'+str(creado['id']))
 body['capacidad']=25
 request('PUT','/observatorios/'+str(creado['id']),body,coordinador,expected=204)
finally:
 request('DELETE','/observatorios/'+str(creado['id']),token=coordinador,expected=204)
request('POST','/auth/registro',{'correo':f'lab15-{time.time_ns()}@example.com','clave':'Visita123!'},expected=201)
print('Pruebas completadas. Falta ejecutar el modo --servicio2-detenido para comprobar 502.')
