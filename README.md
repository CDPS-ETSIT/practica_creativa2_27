# CDPS 2026–27 — Entrega PRAXIS (`TEAM-GXX`)

> **Regla de oro:** en esta práctica **no se evalúa cuánto código ha generado GitHub Copilot**, sino el rigor de vuestra especificación (`spec.md`), el razonamiento arquitectónico (`decisions.adr`), la trazabilidad de vuestros prompts (`docs/PROMPT_JOURNAL.md`) y la supervivencia del sistema ante caos real (`harness.test` + `captures/` + `telemetry/`).
>
> **AVISO IMPORTANTE (Examen oral y examen escrito sin IA):** aunque permitimos usar la IA para generar ficheros durante la práctica, **tanto en el examen oral individual como en el examen escrito presencial (`>= 5.0` obligatorio, sin IA) deberéis conocer, corregir y escribir por vuestra cuenta código en Python, ficheros `Dockerfile`, ficheros `compose.yaml` de Docker Compose y manifiestos YAML de Kubernetes**. Nunca aceptéis código o manifiestos generados por Copilot que no sepáis reescribir y defender sin ayuda.

## Datos del equipo y personalización

- **ID de equipo y hash:** `GXX` / `TEAM_HASH` *(copiar desde vuestra ficha `team_GXX_params.yaml` descargada de Moodle)*
- **Recorrido obligatorio:** `E1_Containers` → `E2_K8s_Core` → `E3_K8s_Resilience` *(+ `E4_K8s_LLM_Optional` opcional)*
- **Eje A (entrada `E2`):** `Traefik` | `HAProxy` | `Envoy-Gateway`
- **Eje B (caos principal `E3`):** `resource_saturation` | `db_network_isolation` | `load_and_pod_eviction`
- **Integrantes (máx. 3):** completar en Moodle y en la portada de la memoria. **No subir DNIs, contraseñas reales ni correos personales a repositorios públicos.**

## Flujo obligatorio (en este orden)

0. **Repositorio en GitHub y alta en GitHub Copilot (obligatorio desde el día 1):** todo el proyecto debe desarrollarse y versionarse en un repositorio compartido de **GitHub** (`cdps-praxis-team-XX`), con *commits* individuales desde la cuenta de GitHub de cada integrante y *tags* de cierre por fase (`v1.0-e1`, `v2.0-e2`, `v3.0-e3`). Al entregar y en la defensa oral deberéis **mostrar el historial completo de GitHub** (*Commits* e *Insights → Contributors*). Para solicitar acceso gratuito a **GitHub Copilot** como estudiante universitario (`@alumnos.upm.es`), seguid la guía oficial: `https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students` (portal: `https://education.github.com/pack`).
1. **Ficha asignada:** guardad vuestro `team_GXX_params.yaml` en la raíz del repositorio y respetad todos los puertos (`APP_PORT`), rangos de réplicas, *namespace* (`cdps-g<NUM>-core`), rutas (`/cdps-status`, `/health-gxx`, `/metrics`), cabecera `X-CDPS-Team`, cuotas de recursos (`wagtail_limits`, `postgres_limits`, `namespace_quota`) e intervalo de *scrape* de Prometheus asignados.
2. **Diseño previo (Paso 0, antes del primer prompt de código):**
   - Completad `spec.md` (parámetros de vuestra ficha, invariantes formales, modos de fallo).
   - Completad `decisions.adr` (arquitectura inicial y mínimo 2 alternativas descartadas por fase).
   - Haced un `git commit -m "paso-0: diseno previo (spec y ADR)"` antes de abrir Copilot.
3. **Construcción auditada (`E1` → `E2` → `E3` [+ `E4`]):**
   - Registrad cada prompt relevante, sus restricciones y **al menos 2 fallos reales ocurridos en vuestro entorno** (con timestamp, hostname, hipótesis errónea y corrección) en `docs/PROMPT_JOURNAL.md`.
   - Implementad `src/` sin requerir `sudo`/`root` local (usando `kubeconfig` activo en `E2–E4`).
4. **Verificación ante caos, capturas y memoria (entrega en PDF):**
   - Ejecutad `bash harness.test` para cada fase, guardad capturas con la marca de agua visible (`X-CDPS-Team` y `/cdps-status`) en `captures/e1..e4/`, rellenad `telemetry/self_report.yaml` y generad la memoria final en **PDF** (podéis redactarla con la plantilla `.docx` en Word/LibreOffice/Google Docs, en Markdown o en LaTeX con `make -C memoria`).

## Checklist de entrega

- [ ] `team_GXX_params.yaml` en la raíz y todos sus parámetros respetados en `src/` y `harness.test`.
- [ ] Todo el proyecto desarrollado en **GitHub** con *commits* individuales de cada integrante, *commit* de diseño previo anterior a `src/`, *tags* `v1.0-e1..v3.0-e3` y captura del historial (`captures/github_history.png`) lista para la memoria y la defensa oral.
- [ ] `spec.md` y `decisions.adr` completos para `E1`, `E2` y `E3` (y `E4` si aplica).
- [ ] `docs/PROMPT_JOURNAL.md` con restricciones y al menos 2 fallos reales documentados con timestamp/hostname.
- [ ] Marca de agua activa: `/cdps-status` (8 campos JSON con `SELECT 1` real, `200`/`503`), título nominal de Wagtail y cabecera `X-CDPS-Team`.
- [ ] `src/` arranca y se limpia desde cero (`define/start/stop/undefine`) sin `sudo` y devuelve `exit 1` ante entradas inválidas.
- [ ] `harness.test` ejecutado, logs en `telemetry/`, `self_report.yaml` completo y capturas legibles en `captures/e1..e4/`.
- [ ] Memoria entregada en **PDF** (`memoria/memoria_TEAM-GXX_CDPS_2627.pdf`, con el fuente `.docx`/`.tex`/`.md` en `memoria/`) con reflexiones individuales firmadas.
