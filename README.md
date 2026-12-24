<img align="left" width="150" style="float: left;" src="https://www.upm.es/sfs/Rectorado/Gabinete%20del%20Rector/Logos/UPM/CEI/LOGOTIPO%20leyenda%20color%20JPG%20p.png">
<img align="right" width="60" style="float: right;" src="https://www.dit.upm.es/images/dit08.gif">

<br/><br/>

# Práctica creativa 2:
# Despliegue de una aplicación escalable y resiliente

## Objetivos

Creación de un escenario completo de despliegue de una aplicación web real (**Wagtail + PostgreSQL 16**), escalable, resiliente y observable que integre los contenidos clave de **Centros de Datos y de Provisión de Servicios (CDPS — 2026–27)**. Para ello se utilizarán tecnologías estándar en la industria (**Docker**, **Docker Compose**, **Kubernetes** y **observabilidad con Prometheus y Grafana**) bajo la metodología **PRAXIS** (*especificación e invariantes primero, auditoría de IA, verificación ante caos y defensa oral*).

El trabajo se realiza en **equipos de máximo 3 personas** a lo largo de **tres bloques consecutivos obligatorios (`10,0` puntos)** y **un bloque opcional (`+1,0` punto / acceso a Matrícula)** sobre la misma aplicación:

- **Bloque 1 (`E1_Containers`, 3,0 puntos):** Despliegue reproducible de Wagtail + PostgreSQL con **Docker y Docker Compose**.
- **Bloque 2 (`E2_K8s_Core`, 4,0 puntos):** Migración del mismo portal a **Kubernetes** con escalado, sondas de salud y alta disponibilidad (`0` errores `502/503`).
- **Bloque 3 (`E3_K8s_Resilience`, 3,0 puntos):** **Observabilidad con Prometheus + Grafana** sobre el mismo despliegue en Kubernetes y verificación de resiliencia bajo carga y fallos en vivo.
- **Bloque 4 Opcional (`E4_K8s_LLM_Optional`, +1,0 punto):** Despliegue de un **asistente editorial con LLM autohospedado** en Kubernetes conectado a Wagtail.

## Descripción

La aplicación base (**Wagtail** en Python/Django, preparada con configuración por variables de entorno, *endpoints* `/cdps-status`, `/cdps-live`, `/metrics`, cabecera `X-CDPS-Team` y comando `init_cdps_site`) y las plantillas de especificación, pruebas y memoria están disponibles en este repositorio plantilla: <https://github.com/CDPS-ETSIT/practica_creativa2_27.git>

```bash
git clone https://github.com/CDPS-ETSIT/practica_creativa2_27.git cdps-praxis-team-GXX
```

*(También podéis pulsar **«Use this template»** en GitHub para crear directamente vuestro repositorio de equipo `cdps-praxis-team-GXX`.)*

### ¿Por qué Wagtail como aplicación base?

Se ha elegido **Wagtail** (el CMS *open source* líder en **Python/Django**) frente a un ejemplo artificial por su doble valor:
- **Relevancia y uso real en la industria:** utilizado en producción en portales críticos de alto tráfico como **Google** (`blog.google`), **NASA (JPL)**, el **NHS** británico (>45 millones de visitas/mes) y la **Fundación Mozilla** (`wagtail.org`).
- **Relevancia técnica para CDPS:** al ser una aplicación real en Python con PostgreSQL 16, estáticos (`WhiteNoise`), servidor WSGI (`Gunicorn`) y migraciones de esquema, permite trabajar separación *stateless/stateful*, `Job` de migraciones, `initContainer`, sondas `readiness`/`liveness`, `preStop`, observabilidad en `/metrics` y (en `E4`) un asistente editorial LLM sin dispersarse en varios lenguajes.

### Reglas de trabajo, GitHub, ficha de equipo y uso de IA

- **Uso obligatorio de GitHub desde el día 1:** todo el proyecto se desarrolla en un repositorio compartido (`cdps-praxis-team-GXX`) con *commits* individuales de cada integrante desde su cuenta personal y *tags* de cierre por bloque (`v1.0-e1`, `v2.0-e2`, `v3.0-e3`, y `v4.0-e4` si aplica). En la entrega y en la defensa oral se revisará el historial completo (*Commits* e *Insights → Contributors*).
- **Ficha personalizada (`team_GXX_params.yaml`):** cada equipo descarga su ficha de Moodle y la guarda en la raíz del repositorio. En ella se fijan el identificador (`TEAM_ID`), huella (`TEAM_HASH`), rango de puertos (`APP_PORT`), rango de réplicas, *namespace* (`cdps-g<NUM>-core`), intervalo de *scrape* de Prometheus, **Eje A** (capa de entrada en `E2`) y **Eje B** (vector de caos observado en `E3`).
- **Paso 0 obligatorio (diseño previo SIN IA):** antes de crear ficheros en `src/` o pedir código a la IA, el equipo completa `spec.md` y `decisions.adr` y realiza el primer *commit* en `main`:
  ```bash
  git add team_GXX_params.yaml spec.md decisions.adr .gitignore README.md
  git commit -m "paso-0: diseno previo (spec y ADR)"
  ```
- **Uso auditado de IA (GitHub Copilot):** se permite y fomenta el uso de **GitHub Copilot** (gratuito para estudiantes `@alumnos.upm.es` en <https://education.github.com/pack> — guía oficial: <https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students>), documentando **al menos 1 auditoría crítica verificable por fase obligatoria** en `docs/PROMPT_JOURNAL.md`.

> **AVISO IMPORTANTE (Examen oral y examen escrito SIN IA):** aunque durante la práctica podéis utilizar GitHub Copilot para generar y depurar ficheros, **tanto en la defensa oral individual como en el examen escrito presencial (`>= 5,0` obligatorio, sin ordenador ni IA) será obligatorio conocer, corregir y escribir por vuestra cuenta código en Python, ficheros `Dockerfile`, ficheros `compose.yaml` y manifiestos YAML de Kubernetes**. Nunca aceptéis código o manifiestos que no sepáis explicar ni modificar sin ayuda.

---

## 1. Despliegue de Wagtail + PostgreSQL con Docker y Docker Compose (3,0 puntos)

En este primer bloque se empaqueta la aplicación semilla ubicada en `src/e1_wagtail/app/` en un contenedor reproducible (todavía sin Kubernetes), separando de forma estricta la aplicación *stateless* (Wagtail) de los datos persistentes (PostgreSQL 16).

```text
  Usuario / curl  ──HTTP :${APP_PORT}──▶  wagtail_cdps_<NUM> (Gunicorn + WhiteNoise, no-root)
                                                  │ TCP 5432 (red cdps-g<NUM>-net)
                                                  ▼
                                         postgres_cdps_<NUM> (postgres:16-alpine, NO expuesto al host)
                                                  │
                                                  ▼
                                         Volumen cdps-g<NUM>-pgdata
```

Requisitos principales:
- **`Dockerfile` reproducible:** imagen base `python:3.12-slim` (sin `:latest`), `collectstatic`, usuario **no-root**, y `entrypoint.sh` que ejecute `migrate`, `init_cdps_site` y `exec gunicorn` como PID 1.
- **`compose.yaml`:** red dedicada `cdps-g<NUM>-net`, volumen nombrado `cdps-g<NUM>-pgdata`, PostgreSQL 16 **sin exponer el puerto `5432` al host**, `healthcheck` real (`pg_isready`) y `depends_on: condition: service_healthy`.
- **CLI de ciclo de vida (`cli_e1.sh`):** comandos `define | start | status | stop | undefine` validando los parámetros de `team_GXX_params.yaml` y abortando con **`exit 1`** ante configuración inválida (`config.invalid.env`).
- **Marca de agua y pruebas de caos (`E1-T1..E1-T6`):** verificar `HTTP 200` y cabecera `X-CDPS-Team` en `/cdps-status`, persistencia real recreando el contenedor de PostgreSQL (`E1-T3`), `docker kill` del contenedor web y parada de PostgreSQL comprobando `HTTP 503`.

**Mejoras opcionales:** `Dockerfile` *multi-stage* + escaneo con `trivy`, proxy inverso TLS local (`Nginx`/`Caddy`), comandos `backup`/`restore` con `pg_dump`/`psql` o ejecución en Podman *rootless*.

---

## 2. Migración a Kubernetes con escalado y alta disponibilidad (4,0 puntos)

Reutilizando exactamente la imagen `cdps-wagtail:g<NUM>` construida en el Bloque 1, se migra el portal a un clúster Kubernetes (`Kind`, `k3s` o `GKE` usando `kubeconfig`, **sin `sudo`**) dentro del *namespace* **`cdps-g<NUM>-core`**.

```text
  Tráfico HTTP ──▶ [Capa de entrada Eje A: Traefik / HAProxy / Envoy-Gateway]
                             │
                             ▼
                  [Service ClusterIP: wagtail]
                   ╱         │         ╲
           [wagtail-1]  [wagtail-2]  [wagtail-3]  (Deployment, readiness/liveness/preStop)
                   ╲         │         ╱
                             ▼
                  [Service ClusterIP: postgres :5432]
                             │
                             ▼
                  [StatefulSet: postgres (1 réplica ──▶ PVC)]
```

Requisitos principales:
- **Configuración y persistencia:** `ConfigMap` + `Secret` (en Git solo `*.example.yaml`, sin contraseñas reales), PostgreSQL en `StatefulSet` (1 réplica) con `PVC` y Wagtail en `Deployment` replicado según el rango `[replicas_min, replicas_max]` y estrategia `rollingUpdate` de vuestra ficha.
- **Arranque ordenado y migraciones seguras:** `initContainer` (`wait-for-db`) esperando a `postgres:5432` y `Job` idempotente para `migrate` e `init_cdps_site`.
- **Alta disponibilidad sin cortes:** `readinessProbe` en `/health-g<NUM>` (con BD), `livenessProbe` en `/cdps-live` (**sin BD**), `lifecycle.preStop` (`sleep 5`) y capa de entrada del **Eje A** (`Traefik`, `HAProxy` o `Envoy-Gateway`).
- **Automatización Python sin `sudo`:** `auto-k8s.py` + `lib_k8s.py` (`define | start | stop | undefine`) leyendo `auto-k8s.json` y validando el rango de réplicas (`exit 1` si es inválido).
- **Pruebas de caos (`E2-T1..E2-T5`):** eliminar **1 único Pod** de Wagtail (`kubectl delete pod --wait=false`) bajo sondeo continuo ($\ge 30$ sondas) demostrando **`0` errores `502/503`**, y borrar `postgres-0` comprobando `0` reinicios en Wagtail y persistencia intacta en el `PVC`.

**Mejoras opcionales:** empaquetado como *Helm Chart* (`upgrade`/`rollback`), `HPA` + `PodDisruptionBudget`, almacenamiento multimedia compartido (`MinIO`/S3) o despliegue en GKE (`europe-southwest1`).

---

## 3. Observabilidad con Prometheus + Grafana y resiliencia bajo carga/caos (3,0 puntos)

Sin cambiar de aplicación ni introducir microservicios, este bloque añade **observabilidad en tiempo real** y pruebas de resiliencia sobre el mismo despliegue **Wagtail + PostgreSQL** del Bloque 2 dentro de `cdps-g<NUM>-core`:

1. **Métricas nativas (`/metrics`):** verificar que Wagtail expone en formato Prometheus `cdps_db_up`, `cdps_db_latency_ms`, `cdps_http_requests_total` y `cdps_status_checks_total`.
2. **Despliegue de Prometheus + Grafana:** desplegar **Prometheus** (configurado mediante `ConfigMap` para raspar `wagtail:8000/metrics` cada `5s`/`10s`/`15s` según vuestra ficha) y **Grafana** (con *datasource* Prometheus y dashboard propio mostrando tasa de peticiones `rate(cdps_http_requests_total[1m])`, códigos `2xx/5xx`, `cdps_db_up` y `cdps_db_latency_ms`), automatizado con `auto-e3.py` / `lib_e3.py`.
3. **Prueba de caos principal observada en vivo (Eje B):** demostrar el vector asignado en vuestra ficha (`load_and_pod_eviction`, `db_outage_observability` o `rolling_update_under_load`) correlacionando los logs con las gráficas de Grafana durante el fallo y la recuperación automática.

**Mejoras opcionales:** alertas en Prometheus/Alertmanager, `postgres_exporter`, autoescalado `HPA`, o *(ampliación avanzada)* límites de recursos (`requests`/`limits`) y `NetworkPolicy`.

---

## 4. Parte opcional: Asistente editorial con LLM autohospedado en Kubernetes (+1,0 punto)

Recomendado solo tras completar y verificar los Bloques 1–3 (vía recomendada para optar a **Matrícula de Honor**):

- Desplegar un motor LLM de pesos abiertos (`Ollama`, `llama.cpp` server o `vLLM`) en `cdps-g<NUM>-llm` exponiendo `/v1/chat/completions`, con sonda `readinessProbe` adecuada al arranque del modelo.
- Conectar un *gateway* editorial (`/llm-g<NUM>/summarize`) para resumir/titular páginas de Wagtail con cabecera `X-CDPS-LLM-Team` y *timeout* estricto de primer token (`TTFT <= T_max` → `Timeout_Graceful`) sin bloquear el CMS.

---

## Estructura del repositorio plantilla

```text
.
├── README.md                 # Esta guía rápida (completar datos del equipo al final)
├── .gitignore                # Protege .env, secretos, kubeconfig y temporales
├── team_GXX_params.yaml      # Ficha personalizada descargada de Moodle (añadir en raíz)
├── spec.md                   # Especificación e invariantes (Paso 0 + evolución E1→E3)
├── decisions.adr             # Decisiones de arquitectura y alternativas descartadas
├── harness.test              # Oráculo ejecutable de pruebas y caos
├── docs/
│   └── PROMPT_JOURNAL.md     # Diario auditado de prompts e incidencias reales de IA
├── src/
│   ├── e1_wagtail/           # Código semilla de Wagtail (/cdps-status, /cdps-live, /metrics)
│   ├── auto-k8s.json         # Parámetros declarativos para E2
│   └── manifests/            # Manifiestos Kubernetes
├── captures/                 # Capturas organizadas en e1/, e2/, e3/ (+ e4/) y github_history.png
├── telemetry/                # Logs de harness.test, consultas PromQL y self_report.yaml
└── memoria/                  # Plantillas de memoria (memoria_cdps_praxis_v2.docx y .tex)
```

### Datos del equipo (completar al crear vuestro repositorio)

- **ID de equipo y hash:** `GXX` / `TEAM_HASH` *(copiar de `team_GXX_params.yaml`)*
- **Eje A (entrada `E2`):** `Traefik` | `HAProxy` | `Envoy-Gateway`
- **Eje B (caos `E3`):** `load_and_pod_eviction` | `db_outage_observability` | `rolling_update_under_load`
- **Integrantes (máx. 3):** completar en Moodle y en la portada de la memoria *(no subir DNIs, contraseñas reales ni correos personales a repositorios públicos)*.

---

## Entrega y evaluación

Cada equipo entrega en Moodle el **enlace a su repositorio GitHub** (`cdps-praxis-team-GXX`, con *tags* `v1.0-e1`, `v2.0-e2`, `v3.0-e3`) y la **memoria final en formato PDF** (`memoria_TEAM-GXX_CDPS_2627.pdf`, redactada desde `memoria/memoria_cdps_praxis_v2.docx`, `.tex`, Google Docs o Markdown, en 8–12 páginas ejecutivas con 6–8 figuras comentadas y reflexiones individuales firmadas).

- **Puntuación de la práctica (`70%` de la asignatura):** $P_0 = 0{,}30\,N_1 + 0{,}40\,N_2 + 0{,}30\,N_3$ (exigiendo $P_0 \ge 5{,}0$ antes de sumar el bonus opcional `E4`: $P = \min(10;\; P_0 + 0{,}10\,N_4)$), evaluando cada bloque con las **5 dimensiones PRAXIS**: Especificación e invariantes (`25%`), ADR (`20%`), Resiliencia y telemetría (`25%`), Auditoría de prompts (`15%`) y Código/GitHub/despliegue (`15%`).
- **Examen escrito presencial SIN IA (`30%` de la asignatura):** `40%` 1.er parcial + `60%` 2.º parcial (mínimo `5,0`).
- **Defensa oral individual (20 min/equipo, SIN IA):** revisión de GitHub y validación negativa (`exit 1`), inyección de caos en vivo + Grafana, traza simultánea en papel y modificación quirúrgica por capas ($\le 180\text{ s}$/persona).

### Checklist antes de entregar

- [ ] `team_GXX_params.yaml` en la raíz y todos sus parámetros respetados en `src/` y `harness.test`.
- [ ] Historial completo en GitHub con *commits* individuales, *commit* de Paso 0 anterior a `src/`, *tags* `v1.0-e1..v3.0-e3` y `captures/github_history.png`.
- [ ] `spec.md`, `decisions.adr` y `docs/PROMPT_JOURNAL.md` completos para `E1`, `E2` y `E3` (y `E4` si aplica).
- [ ] Marca de agua activa: `/cdps-status` (`200`/`503`), título nominal de Wagtail y cabecera `X-CDPS-Team`.
- [ ] `src/` arranca y se limpia desde cero (`define/start/stop/undefine`) sin `sudo` y devuelve `exit 1` ante entradas inválidas.
- [ ] `harness.test` ejecutado, logs en `telemetry/`, `self_report.yaml` completo y capturas legibles en `captures/`.
- [ ] Memoria final entregada en **PDF** (`memoria/memoria_TEAM-GXX_CDPS_2627.pdf`, junto al fuente `.docx`/`.tex`/`.md`) con reflexiones individuales firmadas.
