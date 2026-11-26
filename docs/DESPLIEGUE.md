# Despliegue del laboratorio 15

La solución ejecuta ObservatoriosApi (S14, cuatro capas), TelescopiosApi (catálogo independiente en memoria) y GatewayApi (Ocelot 25, único punto de entrada del cliente). Los tres validan JWT con la misma clave, emisor y audiencia. Los roles siguen en ObservatoriosApi. No hay referencias ni base de datos compartidas con TelescopiosApi.

## Ejecutar localmente

Requisitos: SDK .NET 10, Python 3 y OpenSSL. Abre esta carpeta en VS Code.

```bash
bash scripts/iniciar_local.sh
```

El script restaura/compila y arranca puertos 5087, 5056 y 5100. Genera una clave temporal común sin escribirla en el repositorio. En otra terminal:

```bash
python3 scripts/pruebas.py
```

Para las capturas, abre tres terminales y ejecuta cada servicio separadamente, compartiendo las mismas variables Jwt__Clave, Jwt__Emisor y Jwt__Audiencia. La API también necesita Jwt__Minutos=30, UseInMemoryDatabase=true y DisableHttpsRedirection=true. Puedes usar el script y mostrar sus tres logs/puertos; no expongas la clave en la grabación.

Para el 502, identifica el PID de TelescopiosApi que muestra el script y ejecuta `kill NUMERO_PID`. Mantén los otros dos servicios abiertos. Después:

```bash
python3 scripts/pruebas.py --servicio2-detenido
```

Reinicia el script completo para recuperar TelescopiosApi. La configuración local está en GatewayApi/ocelot.Development.json y se carga al usar ASPNETCORE_ENVIRONMENT=Development. La configuración publicada permanece en ocelot.json con HTTPS y hosts públicos.

## Proveedores elegidos

Render ofrece contenedores Docker gratuitos y HTTPS público para cada servicio. Neon ofrece PostgreSQL administrado gratuito con editor SQL; permite conservar la base fuera de los contenedores. Los planes tienen límites: Render suspende servicios tras inactividad y comparte 750 horas gratuitas mensuales por workspace entre todos los servicios; tres servicios activos permanentemente superarían esa cuota. Úsalos para el laboratorio y revisa las cuotas antes de grabar. Neon también tiene cuotas de almacenamiento y cómputo. No se promete disponibilidad continua.

La API conserva SQL Server como opción y agrega Npgsql para PostgreSQL mediante DatabaseProvider=PostgreSQL. El script usa identity, boolean, varchar y nombres entre comillas. FechaHora conserva la semántica local de S14 con timestamp without time zone. También se reconoce el código PostgreSQL 23505 en el conflicto de correo duplicado, manteniendo la respuesta existente. No se cambian controladores, reglas ni permisos.

Fuentes oficiales consultadas el 25 de noviembre de 2026:
- https://render.com/docs/free
- https://render.com/docs/docker
- https://neon.com/pricing
- https://neon.com/docs/connect/connect-from-any-app
- https://ocelot.readthedocs.io/en/25.0/features/authentication.html

## Servicios publicados

- Gateway: https://lab15-gateway-serva.onrender.com/gateway/observatorios
- Observatorios: https://lab15-observatorios-serva.onrender.com/api/observatorios
- Telescopios: https://lab15-telescopios-serva.onrender.com/api/telescopios (requiere token)
- Hosting: Render Free, región Virginia. Base de datos: Neon Free, neondb.

Las credenciales están únicamente en las variables de entorno de Render.

## 1 Subir el código

Copia el contenido de esta carpeta a tu checkout del repositorio. El ZIP de GitHub no contiene historial ni ramas. Si creas un repositorio nuevo, ejecuta desde esta carpeta:

```bash
git init
git add .
git commit -m "Completar laboratorio 15 con Ocelot y telescopios"
git branch -M main
git remote add origin URL_DE_TU_REPOSITORIO
git push -u origin main
```

Si el remoto ya tiene commits, clónalo primero y copia los archivos allí para conservar su historial. No fuerces el push. No subas claves JWT ni cadenas de conexión.

## 2 Crear la base en Neon

1. En https://console.neon.tech crea un proyecto del plan Free y una base PostgreSQL.
2. Abre SQL Editor en esa base, copia y ejecuta `database/postgresql.sql`.
3. Comprueba que existen Observatorios, Usuarios y ReservasObservacion. Los usuarios de laboratorio usan Visita123! y roles Visitante/Coordinador.
4. En Connect copia host, base, usuario y contraseña. Para Npgsql configura una cadena con este formato (rellena solo en el panel de secretos):

```text
Host=HOST_NEON;Database=BASE;Username=USUARIO;Password=CONTRASEÑA;SSL Mode=VerifyFull;Channel Binding=Require
```

Usa una contraseña generada por el proveedor. No pegues la URI postgres:// directamente en ConnectionStrings__Observatorios.

## 3 Crear los dos microservicios en Render

En https://dashboard.render.com elige New → Web Service, conecta GitHub y selecciona el repositorio. Crea DOS servicios Docker, plan Free. El contexto de construcción es la raíz del repositorio y Root Directory queda vacío si subiste el contenido de esta carpeta a la raíz.

| Campo | Observatorios | Telescopios |
|---|---|---|
| Dockerfile Path | ObservatoriosApi.Api/Dockerfile | TelescopiosApi/Dockerfile |
| Docker Build Context | . | . |
| ASPNETCORE_ENVIRONMENT | Production | Production |
| ASPNETCORE_URLS | http://+:8080 | http://+:8080 |
| Jwt__Clave | MISMA clave secreta de 64 caracteres | MISMA clave |
| Jwt__Emisor | ObservatoriosApi | ObservatoriosApi |
| Jwt__Audiencia | ObservatoriosApi.Clientes | ObservatoriosApi.Clientes |
| Jwt__Minutos | 30 | No requerido |
| DatabaseProvider | PostgreSQL | No requerido |
| UseInMemoryDatabase | false | No requerido |
| DisableHttpsRedirection | true | No requerido |
| ConnectionStrings__Observatorios | Cadena Npgsql de Neon | No requerido |

Genera la clave una vez con `openssl rand -hex 32` y colócala en los tres paneles de variables; no la subas a Git. Render termina TLS: la comunicación pública sigue siendo HTTPS aunque el contenedor escuche HTTP internamente.

Despliega y copia las dos URLs públicas. Comprueba Observatorios en `/api/observatorios` (200) y Telescopios en `/api/telescopios` (401 sin token). Estos accesos directos son verificaciones de infraestructura; las pruebas del cliente van por gateway. Si configuras health checks personalizados, evita una ruta protegida: usa la comprobación TCP predeterminada de Render.

## 4 Configurar y desplegar el gateway

1. Crea otro Web Service Docker Free con `GatewayApi/Dockerfile`, contexto raíz y las variables ASPNETCORE_ENVIRONMENT, ASPNETCORE_URLS, Jwt__Clave, Jwt__Emisor y Jwt__Audiencia de la tabla anterior.
2. Copia la URL pública que Render le asigna. Todavía no envíes tráfico de prueba por él.
3. En tu computadora ejecuta con las TRES URLs reales:

```bash
python3 scripts/configurar_nube.py \
  --api https://TU-API.onrender.com \
  --telescopios https://TU-TELESCOPIOS.onrender.com \
  --gateway https://TU-GATEWAY.onrender.com
```

4. El script modifica ocelot.json con hosts públicos, puerto 443 y esquema https; también genera `docs/RUTAS_PUBLICADAS.md` para pegar en el Word.
5. Haz commit y push de esos dos archivos. Espera a que el gateway se vuelva a desplegar. No son secretos: contienen únicamente direcciones públicas.
6. Abre `https://TU-GATEWAY.onrender.com/gateway/observatorios`. Debe responder 200. El primer acceso puede tardar por el arranque de los planes gratuitos; despierta los dos servicios antes de grabar.

## 5 Repetir las pruebas en la nube

```bash
python3 scripts/pruebas.py \
  --gateway https://TU-GATEWAY.onrender.com \
  --servicio2 https://TU-TELESCOPIOS.onrender.com
```

Toma capturas de los códigos 200, 201, 204, 401, 403 y 404 usando `pruebas.http` con las URLs y tokens reales. El script crea y elimina un observatorio temporal y registra un visitante de prueba. Las cuentas demo son exclusivamente para este laboratorio.

Para el 502, detén/suspende solo Telescopios en el panel y llama a su ruta por el gateway con token. Algunos proveedores responden con su propia página de suspensión (503) en vez de rechazar la conexión. En ese caso NO presentes ese 503 como 502: cambia temporalmente SOLO el downstream de telescopios en ocelot.json a un host DNS inexistente de prueba como `servicio-detenido.invalid`, despliega y ejecuta la prueba de fallo. Explica en el video que es un fallo de conectividad simulado porque el hosting intercepta la suspensión. La demostración de detener el proceso realmente se conserva en local. Restaura inmediatamente el host público y redespliega. La guía pide detener el servicio: si Render permite una detención que produzca 502 real, utiliza esa evidencia preferentemente.

```bash
python3 scripts/pruebas.py --gateway https://TU-GATEWAY.onrender.com \
  --servicio2 https://TU-TELESCOPIOS.onrender.com --servicio2-detenido
```

El resultado depende de cómo Ocelot y el hosting representen la caída; conserva el código real y revisa logs si no coincide. Reactiva Telescopios, restaura la configuración y comprueba 200 con token.

## Entrega

Completa el Word con la explicación, tabla pública generada, enlace GitHub, captura completa del ocelot.json publicado, tres servicios locales y puertos, enlaces de los tres servicios/proveedores y capturas locales/nube. Graba un video de al menos 10 minutos con cámara encendida todo el tiempo siguiendo `docs/SUSTENTACION.md`. Sube el video como no listado o enlace compartido, pruébalo en ventana privada y pega el enlace en el Word. El código preparado no sustituye las capturas ni el video.
