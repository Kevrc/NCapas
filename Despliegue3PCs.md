# Despliegue en 3 computadoras (una capa por PC)

Cada capa corre en una máquina distinta y se comunica **solo por red**:

```
 PC 1 · PRESENTACIÓN            PC 2 · NEGOCIO                      PC 3 · DATOS
 views, forms, templates   ──►  services.py + repositories.py  ──►  PostgreSQL
 (sin BD, sin reglas)  HTTP     API JSON  /api/rpc/...      SQL     (puerto 5432)
 puerto 8000                    puerto 8001                         puerto 5432 (+ Adminer 8081)
```

| PC | Capa | Qué corre | Archivo | Variable `NODE_ROLE` |
|----|------|-----------|---------|----------------------|
| 1 | Presentación | Interfaz web Django | `docker-compose.presentacion.yml` | `presentacion` |
| 2 | Lógica de negocio | `services` + `repositories` + API | `docker-compose.negocio.yml` | `negocio` |
| 3 | Acceso a datos | PostgreSQL (+ Adminer) | `docker-compose.datos.yml` | – (no es Django) |

**Cómo se separan de verdad:**
- La **PC 1** usa `django.db.backends.dummy`: no tiene base de datos configurada, así que si algún código intentara usar el ORM fallaría. Todo lo que muestra lo pide a la PC 2.
- Las vistas importan los services desde `eventos/gateway.py`: en la PC 1 son proxies (`eventos/remote.py`) que hacen `POST /api/rpc/<Servicio>/<metodo>/` a la PC 2; en la PC 2 son los services reales.
- La **PC 2** (`eventos/api.py`) solo ejecuta los métodos públicos de los `*Service`, exige la cabecera `X-API-Key`, y devuelve los errores de negocio (`ValidationError`) como HTTP 422 para que la PC 1 los muestre igual que antes.
- La **PC 3** solo es la base de datos. Las migraciones las aplica la PC 2 al arrancar.

## 0. Requisitos (las 3 PCs)

- Docker Desktop corriendo y el repositorio clonado en la rama `separacion-3-pcs`.
- Las 3 PCs en la **misma red** (mismo Wi-Fi/hotspot). Averigua la IP de cada una con `ipconfig` (IPv4).
- Elijan una **clave compartida** (`API_KEY`) para PC 1 y PC 2. En el ejemplo: `demo-2026`.

## 1. PC 3 – Datos (empezar por esta)

```powershell
# Abrir el puerto de PostgreSQL y Adminer en el firewall de Windows (PowerShell como administrador)
New-NetFirewallRule -DisplayName "Eventos PostgreSQL" -Direction Inbound -Protocol TCP -LocalPort 5432 -Action Allow
New-NetFirewallRule -DisplayName "Eventos Adminer"    -Direction Inbound -Protocol TCP -LocalPort 8081 -Action Allow

docker compose -f docker-compose.datos.yml up -d
docker compose -f docker-compose.datos.yml ps        # db debe quedar "healthy"
ipconfig                                             # anota tu IPv4 -> IP_PC3
```

Adminer queda en el puerto 8081 (cámbialo con `$env:ADMINER_PORT = "9090"` si también está ocupado; el 8080 suele tenerlo Oracle u otros programas).
Si PostgreSQL falla con "ports are not available" en el 5432, ya tienes un PostgreSQL local corriendo: detenlo o cambia el puerto publicado.

Credenciales por defecto: BD `eventos_db`, usuario `eventos_user`, clave `eventos_pass`
(se pueden cambiar con `DB_NAME`, `DB_USER`, `DB_PASSWORD`; la PC 2 debe usar los mismos).

## 2. PC 2 – Negocio

```powershell
New-NetFirewallRule -DisplayName "Eventos API negocio" -Direction Inbound -Protocol TCP -LocalPort 8001 -Action Allow

$env:DB_HOST = "IP_PC3"
$env:API_KEY = "demo-2026"
docker compose -f docker-compose.negocio.yml up --build
```

Comprobar (desde cualquier PC): `http://IP_PC2:8001/api/salud/` debe mostrar `"base_datos": {"ok": true, "motor": "postgresql", ...}`.
Si `ok` es `false`, la PC 2 no llega a la PC 3: revisar IP, firewall y que estén en la misma red.

## 3. PC 1 – Presentación

```powershell
$env:NEGOCIO_URL = "http://IP_PC2:8001"
$env:API_KEY = "demo-2026"
docker compose -f docker-compose.presentacion.yml up --build
```

Abrir `http://localhost:8000` (o `http://IP_PC1:8000` desde otro dispositivo).

> En Git Bash / Linux / macOS usar `export NEGOCIO_URL=...` en lugar de `$env:NEGOCIO_URL = ...`.

## 4. Guion para demostrar que son 3 capas separadas

1. **PC 3:** abrir Adminer (`http://localhost:8081`, sistema *PostgreSQL*, servidor `db`) y mostrar las tablas `eventos_*` vacías.
2. **PC 1:** crear un deporte en la web. La PC 1 no tiene base de datos: muestra que la petición viaja a la PC 2.
3. **PC 2:** en la consola de `negocio` se ve `POST /api/rpc/DeporteService/crear/`. Probar una regla de negocio (crear el mismo deporte otra vez, o un evento en el pasado): el rechazo lo decide la PC 2.
4. **PC 3:** refrescar Adminer: aparece la fila nueva en `eventos_deporte`.
5. **Tolerancia a fallos:** apagar la PC 2 y recargar la PC 1: muestra *"Capa de negocio no disponible"* (HTTP 503). Apagar solo la PC 3: la PC 2 devuelve error en `/api/salud/`.

## Probar todo en una sola máquina (sin 3 PCs)

```bash
# Terminal A (datos):      docker compose -f docker-compose.datos.yml up -d
# Terminal B (negocio):    NODE_ROLE=negocio DB_HOST=localhost python manage.py migrate
#                          NODE_ROLE=negocio DB_HOST=localhost python manage.py runserver 8001
# Terminal C (presentación): NODE_ROLE=presentacion NEGOCIO_URL=http://localhost:8001 python manage.py runserver 8000
```

Sin `NODE_ROLE` el proyecto sigue funcionando como antes (`monolito`, `docker-compose.yml`, SQLite o PostgreSQL).

## Problemas frecuentes

| Síntoma | Causa probable |
|---------|----------------|
| PC 1 muestra "Capa de negocio no disponible" | `NEGOCIO_URL` mal, PC 2 apagada o puerto 8001 bloqueado por el firewall |
| "rechazó la API_KEY" | `API_KEY` distinta en PC 1 y PC 2 |
| `/api/salud/` con `"ok": false` | PC 2 no llega a PostgreSQL: `DB_HOST` incorrecto, puerto 5432 bloqueado, o credenciales distintas |
| `DisallowedHost` / HTTP 400 | Se definió `ALLOWED_HOSTS` sin incluir la IP usada (por defecto acepta cualquiera) |

## Seguridad (solo para la demo)

La clave `API_KEY`, la contraseña de PostgreSQL y el tráfico HTTP sin cifrar son válidos para una práctica en red local.
En un despliegue real se usarían secretos propios, HTTPS entre capas y una red privada entre PC 2 y PC 3.

## Límites conocidos de esta separación

- El código de los modelos (`models.py`) existe en las PCs 1 y 2: la PC 1 lo usa solo como definición para formularios y plantillas, nunca consulta la BD.
- El `/admin/` de Django solo está en modo monolito (necesita base de datos).
- Los resultados viajan completos (p. ej. la lista de eventos incluye sus árbitros, categorías y participantes); es suficiente para el volumen de la demo.
