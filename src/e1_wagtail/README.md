# Escenario 1 (`E1_Containers`) — Esqueleto base Wagtail + PostgreSQL 16

Este directorio contiene el **esqueleto mínimo funcional de la aplicación Wagtail** (equivalente al repositorio semilla `bookinfo` de la PC2 clásica), para que centréis vuestro esfuerzo en la ingeniería de despliegue, especificación, resiliencia y auditoría PRAXIS.

## Qué ya viene preparado en `app/`
- `app/manage.py` y `app/requirements.txt` (`Django`, `wagtail`, `psycopg[binary]`, `gunicorn`, `whitenoise`).
- `app/cdps_cms/settings.py`: configuración 100% externalizada por variables de entorno (PostgreSQL obligatorio, WhiteNoise, `TEAM_ID`/`TEAM_HASH`/`SITE_TITLE`).
- `app/cdps_cms/views.py` y `urls.py`: middleware `X-CDPS-Team`, sonda `/cdps-live` y *endpoint* `/cdps-status` (con `SELECT 1` real, `HTTP 200`/`503` y soporte para alias `CDPS_READINESS_ALIAS` en `E2`).
- `app/cdps_cms/management/commands/init_cdps_site.py`: comando idempotente `python manage.py init_cdps_site`.
- `.env.example` y `config.invalid.env`.

## Qué debe diseñar, especificar y construir vuestro equipo (tras el commit de diseño previo)
1. `app/entrypoint.sh` (`migrate --noinput`, `init_cdps_site`, `exec gunicorn ...`).
2. `Dockerfile` (`python:3.12-slim`, usuario no-root UID `1000`, `collectstatic --noinput`, imagen `cdps-wagtail:g<NUM>`).
3. `compose.yaml` (`postgres:16-alpine`, red `cdps-g<NUM>-net`, volumen `cdps-g<NUM>-pgdata`, `pg_isready` healthcheck, contenedores `wagtail_cdps_<NUM>` y `postgres_cdps_<NUM>`, sin exponer `5432`).
4. `cli_e1.sh` (`define | start | status | stop | undefine` validando los parámetros de `team_GXX_params.yaml` y abortando con `exit 1`).
