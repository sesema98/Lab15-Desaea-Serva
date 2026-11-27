# Estado de verificación

Actualizado el 26 de noviembre de 2026.

## Resultados locales compartidos por Sergio

- Restauración y compilación de la solución completa correctas, incluidos GatewayApi, TelescopiosApi y las cuatro capas de ObservatoriosApi.
- Los tres servicios iniciaron en puertos 5100, 5056 y 5087.
- El script de pruebas terminó correctamente: login, consultas, registro, creación, actualización, eliminación y protección JWT/roles; respuestas 200, 201, 204, 401, 403 y 404.
- Tras detener el proceso que escuchaba en 5056, la prueba de caída devolvió 502 en telescopios y 200 en observatorios.
- Estos resultados se basan en la salida de terminal que Sergio compartió en la conversación.

## Revisión realizada en esta sesión

- Se validaron JSON, XML de proyectos y solución, sintaxis Python y Bash.
- Se verificó el generador de configuración de nube: siete rutas, HTTPS, puerto 443 y BaseUrl. Se restauró la configuración local después de esa prueba.
- No hay claves JWT ni cadenas de conexión en los appsettings revisados.

## Verificación en la nube realizada el 26 de noviembre de 2026

- Repositorio publicado en https://github.com/sesema98/Lab15-Desaea-Serva.
- Base neondb creada en Neon Free; tablas Observatorios, Usuarios y ReservasObservacion.
- Tres servicios Docker desplegados en Render Free. La misma clave JWT, emisor y audiencia están configurados en sus variables de entorno. La conexión de Neon solo está en ObservatoriosApi.
- Gateway publicado con siete rutas HTTPS, hosts públicos y puerto 443. Configuración local conservada en ocelot.Development.json.
- Gateway compilado después del ajuste: cero advertencias y cero errores.
- Se ejecutó scripts/pruebas.py contra https://lab15-gateway-serva.onrender.com y https://lab15-telescopios-serva.onrender.com. Terminó con código de salida 0.
- Pasaron login y registro, consultas de ambos servicios, perfil, acceso a reservas, validación de token inválido, autorización por rol y creación/actualización/eliminación de un observatorio temporal. Respuestas verificadas: 200, 201, 204, 401, 403 y 404.
- Comprobación directa sin token en Telescopios: 401.
- Captura real del despliegue del gateway: docs/evidencias/gateway-render.png.

## Capturas del cliente HTTP y prueba de caída

- Cliente propio en scripts/cliente_http.py: envía solicitudes reales con urllib, conserva códigos/cabeceras/cuerpos y oculta JWT y contraseñas en su interfaz. Las imágenes del Word son capturas del navegador, no paneles reconstruidos.
- Sesión local aislada en puertos 5210 (gateway), 5287 (Observatorios) y 5256 (Telescopios), con una clave JWT temporal común. Los puertos habituales 5100/5087/5056 se conservan.
- Verificadas 12 solicitudes normales por entorno: login por dos roles, consultas, creación, actualización, eliminación, 401 sin token, 403 por rol y 404. Acceso directo al servicio 2 sin token: 401.
- Local: se detuvo solo el proceso hijo de Telescopios de esta sesión. Su ruta devolvió 502 y Observatorios continuó en 200. Después se reanudó.
- Nube: se suspendió Telescopios en Render. El proveedor devolvió 503; DownstreamUnavailableHandler lo normaliza a 502 en el gateway y añade X-Lab15-Upstream-Status: 503. Observatorios continuó en 200. No se cambió el host a un dominio ficticio para esta prueba.
- Gateway compilado con cero advertencias y cero errores. Commit 62e6a99 desplegado y verificado en Render. Telescopios se reactivó después de capturar la caída.

## Reproducir el cliente de capturas

```bash
dotnet build ObservatoriosApi.slnx
python3 scripts/cliente_http.py
```

Abrir http://localhost:8767. El cliente inicia tres procesos propios y usa datos en memoria para las pruebas locales. La vista permite seleccionar Local o Nube. Los botones de detener/reanudar solo controlan el proceso local creado por este script. La suspensión de nube se realiza desde Render. Ctrl+C termina los procesos de esta sesión.

## Pendiente

Grabar el video de sustentación de mínimo 10 minutos, con cámara encendida, y añadir su enlace accesible al Word.

## Cliente separado para las pruebas de nube

Para iniciar las pruebas HTTPS sin lanzar procesos .NET locales:

```bash
python3 scripts/cliente_nube.py
```

Abrir http://localhost:8768. También se puede abrir scripts/abrir_nube.command desde Finder. Mantener la terminal abierta durante la grabación. Este cliente solo admite el entorno Nube y no tiene controles para detener procesos locales. La suspensión y reactivación del servicio publicado se realizan en Render.
