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

## Pendiente

Publicación en GitHub, base PostgreSQL en la nube, despliegue de los tres servicios, configuración de URLs públicas, pruebas y capturas en nube y video de sustentación.
