from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,time,threading,secrets,subprocess,os,signal,socket,html,shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/cliente-http'; OUT.mkdir(parents=True,exist_ok=True)
results={e:json.loads((OUT/(e+'.json')).read_text()) for e in ['local','nube'] if (OUT/(e+'.json')).exists()}; tokens={}; procs={}; lock=threading.Lock()
local_env={**os.environ,'Jwt__Clave':secrets.token_hex(32),'Jwt__Minutos':'60','Jwt__Emisor':'ObservatoriosApi','Jwt__Audiencia':'ObservatoriosApi.Clientes','UseInMemoryDatabase':'true','DisableHttpsRedirection':'true','ASPNETCORE_ENVIRONMENT':'Development','DOTNET_EnableDiagnostics':'0','DOTNET_USE_POLLING_FILE_WATCHER':'1','DOTNET_HOSTBUILDER__RELOADCONFIGONCHANGE':'false'}
for i in range(7):local_env[f'Routes__{i}__DownstreamHostAndPorts__0__Port']='5256' if i==6 else '5287'
local_env['GlobalConfiguration__BaseUrl']='http://localhost:5210'
def start(pr,port):
 log=open(OUT/(pr+'.log'),'ab'); p=subprocess.Popen([shutil.which('dotnet') or 'dotnet',str(ROOT/pr/'bin/Debug/net10.0'/(pr+'.dll')),'--urls','http://localhost:'+str(port)],cwd=ROOT/pr,env=local_env,stdout=log,stderr=subprocess.STDOUT); procs[pr]=p
 return p.pid
def call(env,name,method,path,expected,body=None,role=None,direct=False):
 base=('http://localhost:5256' if direct else 'http://localhost:5210') if env=='local' else ('https://lab15-telescopios-serva.onrender.com' if direct else 'https://lab15-gateway-serva.onrender.com')
 url=base+path;headers={'Accept':'application/json'}
 if body is not None:headers['Content-Type']='application/json'
 if role:headers['Authorization']='Bearer '+tokens[env][role]
 req=Request(url,data=json.dumps(body).encode() if body is not None else None,headers=headers,method=method); t=time.monotonic()
 try:
  with urlopen(req,timeout=120) as r:status,reason,data,rh=r.status,r.reason,r.read(),dict(r.headers)
 except HTTPError as r:status,reason,data,rh=r.code,r.reason,r.read(),dict(r.headers)
 raw=data.decode(errors='replace')
 try:obj=json.loads(raw) if raw else None
 except ValueError:obj=raw
 shown=obj
 if isinstance(obj,dict) and 'token' in obj:shown={**obj,'token':'[oculto]'}
 sent={**headers}
 if role:sent['Authorization']='Bearer [oculto; JWT obtenido por login]'
 bodyshown={**body} if body else body
 if bodyshown and 'clave' in bodyshown:bodyshown['clave']='[oculta]'
 row={'name':name,'environment':env,'method':method,'url':url,'status':status,'reason':reason,'expected':expected,'milliseconds':round((time.monotonic()-t)*1000),'date':datetime.now(ZoneInfo('America/Lima')).isoformat(timespec='seconds'),'requestHeaders':sent,'requestBody':bodyshown,'responseHeaders':{k:v for k,v in rh.items() if k.lower() in ['content-type','server','date','content-length','www-authenticate','location','x-lab15-upstream-status']},'responseBody':shown}
 results.setdefault(env,[]).append(row); (OUT/(env+'.json')).write_text(json.dumps(results[env],ensure_ascii=False,indent=2))
 print(env,method,path,status,flush=True)
 return obj,row

def suite(env):
 results[env]=[];tokens[env]={}
 for role in ['visitante','coordinador']:
  obj,r=call(env,'Login '+role,'POST','/gateway/auth/login',200,{'correo':role+'@observatorios.test','clave':'Visita123!'})
  if r['status']!=200:raise RuntimeError('El login no respondió 200')
  tokens[env][role]=obj['token']
 call(env,'Consulta pública','GET','/gateway/observatorios',200)
 call(env,'Catálogo con JWT','GET','/gateway/telescopios',200,role='visitante')
 call(env,'Detalle con el mismo JWT','GET','/gateway/telescopios/1',200,role='visitante')
 call(env,'Sin token','GET','/gateway/telescopios',401)
 call(env,'Protección directa del microservicio','GET','/api/telescopios',401,direct=True)
 body={'nombre':'Prueba capturas '+str(int(time.time())),'ciudad':'Huancayo','capacidad':25,'activo':True}
 call(env,'Visitante sin permiso de escritura','POST','/gateway/observatorios',403,body,'visitante')
 call(env,'Recurso inexistente','GET','/gateway/observatorios/2147483647',404)
 obj,r=call(env,'Creación como Coordinador','POST','/gateway/observatorios',201,body,'coordinador')
 if r['status']==201:
  ident=obj['id']
  try:
   body['capacidad']=30
   call(env,'Actualización como Coordinador','PUT','/gateway/observatorios/'+str(ident),204,body,'coordinador')
  finally:call(env,'Eliminación del registro temporal','DELETE','/gateway/observatorios/'+str(ident),204,role='coordinador')
 return results[env]
HTML='''<!doctype html><html lang="es"><meta charset="utf-8"><title>Cliente HTTP del laboratorio 15</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f7;color:#142536;font:14px Arial}header{background:#132d44;color:white;padding:15px 24px}h1{font-size:20px;margin:0 0 5px}.sub{color:#c7d9e7}nav{padding:12px 24px;background:white;border-bottom:1px solid #ccc;display:flex;gap:10px;align-items:center}button,select{padding:8px 12px;font:14px Arial;cursor:pointer;border:1px solid #9aaeba;border-radius:4px;background:white}button{background:#0877a5;color:white;border:0}main{padding:12px 24px}.card{background:white;border:1px solid #ccd7df;border-radius:5px;margin-bottom:12px;padding:13px 16px}.line{display:flex;justify-content:space-between;gap:10px}.status{font:bold 22px Arial;color:#11633c}.bad{color:#a32d2d}.url{font:13px Menlo,monospace;background:#edf3f7;padding:8px;overflow-wrap:anywhere;margin:9px 0}.details{display:grid;grid-template-columns:1fr 1.6fr;gap:20px}h2{font-size:15px;margin:0 0 7px}h3{font-size:12px;color:#506879;margin:8px 0 5px}pre{font:12px/1.35 Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:0}.meta{font:12px Arial;color:#506879}#note{padding-left:12px}small{display:block;margin-top:8px;color:#506879}</style>
<header><h1>Cliente HTTP del laboratorio 15</h1><div class="sub">Sergio Serva · Gateway Ocelot · Solicitudes reales enviadas desde este cliente</div></header>
<nav><label>Entorno <select id="env"><option value="local">Local · 5210</option><option value="nube">Nube · HTTPS</option></select></label><button id="run">Ejecutar pruebas</button><button id="failure">Probar caída 502 y continuidad</button><label>Vista <select id="view"><option value="all">Todas</option><option value="success">200 y 201</option><option value="security">401, 403 y 404</option><option value="write">204 actualización y eliminación</option><option value="failure">502 y continuidad</option><option value="jwt">200 catálogo y detalle con JWT</option><option value="direct">401 acceso directo</option></select></label><span id="note">Sin ejecutar</span></nav><div id="local-controls" style="padding:8px 24px"><button id="stop">Detener Telescopios local de esta sesión</button> <button id="resume">Reanudar Telescopios local</button></div><main id="results"></main>
<script>
const $=x=>document.getElementById(x); let data=[];
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));const fmt=x=>x===null?'(sin cuerpo)':typeof x==='string'?(x.length>1200?x.slice(0,800)+'\\n[... cuerpo HTML truncado en esta vista ...]':x):JSON.stringify(x,null,2);
function render(){$('local-controls').style.display=$('env').value==='local'?'block':'none';const v=$('view').value;let rows=data.filter(r=>v==='all'||(v==='success'&&['Consulta pública','Creación como Coordinador'].includes(r.name))||(v==='security'&&['Sin token','Visitante sin permiso de escritura','Recurso inexistente'].includes(r.name))||(v==='write'&&r.status===204)||(v==='failure'&&r.name.includes('caída'))||(v==='jwt'&&r.name.includes('JWT'))||(v==='direct'&&r.name.includes('directa')));$('results').innerHTML=rows.map(r=>`<section class="card"><div class="line"><h2>${esc(r.name)}</h2><span class="status ${r.status===r.expected?'':'bad'}">HTTP ${esc(r.status)} ${esc(r.reason)}</span></div><div class="meta">${esc(r.environment==='local'?'LOCAL':'NUBE HTTPS')} · ${esc(r.date)} · ${r.milliseconds} ms · esperado ${r.expected}</div><div class="url"><b>${esc(r.method)}</b> ${esc(r.url)}</div><div class="details"><div><h3>Solicitud</h3><pre>${esc(fmt(r.requestHeaders))}</pre>${r.requestBody?'<h3>JSON enviado</h3><pre>'+esc(fmt(r.requestBody))+'</pre>':''}</div><div><h3>Cabeceras recibidas</h3><pre>${esc(fmt(r.responseHeaders))}</pre><h3>Cuerpo recibido</h3><pre>${esc(fmt(r.responseBody))}</pre></div></div></section>`).join('');}
async function send(action){$('note').textContent='Enviando solicitudes…';$('run').disabled=$('failure').disabled=true;try{let res=await fetch('/execute',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({environment:$('env').value,action})});let p=await res.json();data=p.results||[];render();$('note').textContent=p.error||`${data.filter(r=>r.status===r.expected).length}/${data.length} respuestas esperadas`;}catch(e){$('note').textContent=e.message}finally{$('run').disabled=$('failure').disabled=false}}
$('stop').onclick=()=>send('stop');$('resume').onclick=()=>send('resume');$('run').onclick=()=>send('suite');$('failure').onclick=()=>send('failure');$('view').onchange=render;$('env').onchange=async()=>{let r=await fetch('/results?environment='+$('env').value);data=await r.json();render();$('note').textContent='Historial de esta sesión';};
</script></html>'''
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  if self.path=='/':self.reply(HTML.encode(),'text/html; charset=utf-8')
  elif self.path=='/services':
   rows=[]
   for name,port in [('GatewayApi',5210),('ObservatoriosApi.Api',5287),('TelescopiosApi',5256)]:
    try:
     with socket.create_connection(('127.0.0.1',port),timeout=2):active='Escuchando'
    except OSError:active='Sin conexión'
    rows.append(f'<tr><td>{name}</td><td>{procs[name].pid}</td><td>http://localhost:{port}</td><td>{active}</td></tr>')
   page='<html lang=es><meta charset=utf-8><title>Servicios locales del laboratorio 15</title><style>body{font:18px Arial;margin:40px;color:#142536}h1{font-size:28px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:18px;text-align:left}th{background:#e7f2f8}small{color:#526879}</style><h1>Servicios locales del laboratorio 15</h1><p>Sesión aislada de pruebas · Sergio Serva</p><table><tr><th>Proyecto .NET</th><th>PID</th><th>Dirección</th><th>Puerto TCP</th></tr>'+''.join(rows)+'</table><p><small>Comprobación TCP realizada al abrir esta página: '+datetime.now(ZoneInfo('America/Lima')).isoformat(timespec='seconds')+'</small></p></html>'
   self.reply(page.encode(),'text/html; charset=utf-8')
  elif self.path.startswith('/results?environment='):
   env=self.path.split('=')[-1];self.reply(json.dumps(results.get(env,[]),ensure_ascii=False).encode())
  else:self.send_error(404)
 def do_POST(self):
  if self.path!='/execute':return self.send_error(404)
  if self.headers.get('Origin') not in [None,'http://localhost:8767','http://127.0.0.1:8767','http://localhost:8768','http://127.0.0.1:8768']:return self.send_error(403)
  try:
   p=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))));env=p['environment'];assert env in ['local','nube']
   with lock:
    if p['action']=='suite':suite(env)
    elif p['action']=='stop':
     assert env=='local'
     proc=procs['TelescopiosApi'];proc.terminate();proc.wait(timeout=10)
    elif p['action']=='resume':
     assert env=='local'
     if procs['TelescopiosApi'].poll() is not None:start('TelescopiosApi',5256)
    elif p['action']=='failure':
     if env not in tokens:
      obj,r=call(env,'Login visitante','POST','/gateway/auth/login',200,{'correo':'visitante@observatorios.test','clave':'Visita123!'})
      tokens[env]={'visitante':obj['token']}
     call(env,'Telescopios durante la caída','GET','/gateway/telescopios',502,role='visitante')
     call(env,'Observatorios durante la caída','GET','/gateway/observatorios',200)
     (OUT/(env+'-failure.json')).write_text(json.dumps(results[env],ensure_ascii=False,indent=2))
    else:raise ValueError('Acción no permitida')
   payload={'results':results[env]}
  except Exception as e:payload={'results':results.get(env,[]),'error':str(e)}
  self.reply(json.dumps(payload,ensure_ascii=False).encode())
 def reply(self,b,ctype='application/json'):
  self.send_response(200);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
if __name__=='__main__':
 for name,port in [('ObservatoriosApi.Api',5287),('TelescopiosApi',5256),('GatewayApi',5210)]:print('Inicio aislado',name,start(name,port),flush=True)
 (OUT/'child-pids.json').write_text(json.dumps({k:v.pid for k,v in procs.items()}))
 try:ThreadingHTTPServer(('127.0.0.1',8767),Handler).serve_forever()
 finally:
  for p in procs.values():
   if p.poll() is None:p.terminate()
