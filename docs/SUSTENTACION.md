# Sustentación del laboratorio 15

## Tema y arquitectura

Mi API administra observatorios astronómicos y reservas de visitas. Conserva las cuatro capas, el registro y login JWT de la semana 14. Agregué TelescopiosApi, que mantiene un catálogo en memoria con lista y consulta por identificador. Es independiente: no importa clases del otro servicio ni se conecta a su base. GatewayApi recibe al cliente y distribuye las solicitudes con Ocelot.

## Tabla local

| Upstream en localhost:5100 | Método | Downstream | Token |
|---|---|---|---|
| /gateway/auth/{everything} | POST | localhost:5087/api/auth/{everything} | No |
| /gateway/auth/perfil | GET | localhost:5087/api/auth/perfil | Sí |
| /gateway/observatorios{everything} | GET | localhost:5087/api/observatorios{everything} | No, salvo reservas anidadas |
| /gateway/observatorios{everything} | POST PUT DELETE | localhost:5087/api/observatorios{everything} | Sí |
| /gateway/observatorios/{id}/reservas | GET | localhost:5087/api/observatorios/{id}/reservas | Sí y Coordinador en API |
| /gateway/reservasobservacion{everything} | GET POST PUT DELETE | localhost:5087/api/reservasobservacion{everything} | Sí |
| /gateway/telescopios{everything} | GET | localhost:5056/api/telescopios{everything} | Sí |

La ruta anidada tiene prioridad 10 para que conserve la protección de S14. La lista y el detalle de observatorios son públicos; reservas y perfil conservan sus permisos existentes. La tabla con direcciones de nube se genera al configurar las URLs reales.

## Respuestas para explicar

1. El cliente usa una sola dirección y no necesita conocer los puertos ni hosts de los servicios. El gateway centraliza las rutas y puede verificar autenticación antes de reenviar. Si cambia un host interno, actualizo el gateway.
2. En /gateway/telescopios/1 el upstream es lo que conoce el cliente. Ocelot lo transforma en /api/telescopios/1 en el host del catálogo. Cambian el prefijo, host y puerto; se conserva el identificador mediante el comodín.
3. El token se valida en el gateway y en ambos servicios: firma, emisor, audiencia y expiración. El gateway rechaza pronto las solicitudes inválidas y los servicios también quedan protegidos ante llamadas directas. La API original decide los roles y devuelve 403 a un Visitante que intenta escribir observatorios. Repetir la validación agrega cómputo y exige mantener sincronizados clave, audiencia y emisor.
4. Al detener Telescopios, la llamada a su ruta falla; las de observatorios pueden seguir funcionando. Debo mostrar el código real observado en la prueba y no asumir un 502 sin ejecutarla. La desventaja que se evidencia es la complejidad de operar tres procesos, distribuir la configuración JWT y diagnosticar fallos de red. Una operación que afectara datos de varios servicios requeriría coordinación adicional de transacciones.

## Guion de al menos 10 minutos

- 0:00–1:30: presentarme, describir el tema y mostrar los tres proyectos y sus responsabilidades.
- 1:30–3:00: explicar independencia de Telescopios, sus dos GET y los puertos locales; mostrar evidencia de ejecución.
- 3:00–4:30: recorrer el ocelot.json publicado completo, comodines, métodos, prioridad y hosts HTTPS.
- 4:30–6:00: explicar validación JWT, variables secretas y roles; mostrar login por gateway sin revelar la clave.
- 6:00–8:30: demostrar en el gateway de nube 200, 201, 204, 401, 403 y 404. Mostrar 401 directo en Telescopios sin token.
- 8:30–10:00: detener el segundo servicio, demostrar el fallo real y comprobar que observatorios responde. Restaurar el servicio.
- 10:00–11:30: responder las preguntas, explicar Render/Neon, adaptación PostgreSQL y concluir.

Mantener cámara encendida durante toda la grabación. Las pruebas y sus capturas deben ser reales. Verificar el enlace en privado antes de entregar.

## Observaciones y conclusiones propuestas

- El gateway permite acceder a observatorios y telescopios desde una dirección común, mediante rutas upstream que se traducen a rutas downstream.
- Mantener la validación en los servicios protege sus direcciones públicas incluso cuando una solicitud evita el gateway.
- Autenticación y autorización cumplen funciones distintas: el token válido identifica al usuario y el rol Coordinador habilita las operaciones restringidas.
- PostgreSQL permite alojar la base fuera del proceso; se adaptaron el proveedor EF Core y el script, conservando las reglas de la API.
- Los planes gratuitos reducen el costo de la demostración, pero agregan arranques lentos y límites de uso que deben considerarse antes de exponer.

Añade los resultados que observes en tus ejecuciones local y publicada antes de presentar estas conclusiones como experiencia completada.
