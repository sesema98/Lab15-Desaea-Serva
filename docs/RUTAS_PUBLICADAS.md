# Rutas publicadas

| Upstream | Métodos | Downstream | Token |
|---|---|---|---|
| https://lab15-gateway-serva.onrender.com/gateway/auth/{everything} | POST | https://lab15-observatorios-serva.onrender.com:443/api/auth/{everything} | No |
| https://lab15-gateway-serva.onrender.com/gateway/auth/perfil | GET | https://lab15-observatorios-serva.onrender.com:443/api/auth/perfil | Sí |
| https://lab15-gateway-serva.onrender.com/gateway/observatorios{everything} | GET | https://lab15-observatorios-serva.onrender.com:443/api/observatorios{everything} | No |
| https://lab15-gateway-serva.onrender.com/gateway/observatorios{everything} | POST, PUT, DELETE | https://lab15-observatorios-serva.onrender.com:443/api/observatorios{everything} | Sí |
| https://lab15-gateway-serva.onrender.com/gateway/reservasobservacion{everything} | GET, POST, PUT, DELETE | https://lab15-observatorios-serva.onrender.com:443/api/reservasobservacion{everything} | Sí |
| https://lab15-gateway-serva.onrender.com/gateway/observatorios/{id}/reservas | GET | https://lab15-observatorios-serva.onrender.com:443/api/observatorios/{id}/reservas | Sí |
| https://lab15-gateway-serva.onrender.com/gateway/telescopios{everything} | GET | https://lab15-telescopios-serva.onrender.com:443/api/telescopios{everything} | Sí |
