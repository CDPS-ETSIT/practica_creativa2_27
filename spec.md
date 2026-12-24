# Especificación Formal del Sistema — `TEAM-XX`

- **Escenario:** `[E1_Containers | E2_K8s_Core | E3_K8s_Resilience | E4_K8s_LLM_Optional]`
- **Versión de especificación:** `v0.1` *(incrementar `Spec_Revisions` cada vez que cambie el contrato)*
- **Commit de diseño previo (Paso 0):** `<hash-git-antes-del-primer-prompt>`
- **Estado del diseño previo:** `[PENDIENTE | APROBADO]`

## 1. Fronteras y parámetros del sistema

- **Namespace Kubernetes:** `cdps-team-xx`
- **Privilegios requeridos:** usuario estándar con `kubeconfig` válido (`sudo` prohibido en CLI).
- **Límites operativos (ejemplo — adaptar a vuestro escenario):**
  - Rango válido de réplicas (`E2`): `n ∈ [replicas_min, replicas_max]` (fuera de rango ⇒ `exit 1`).
  - Observabilidad (`E3`): `/metrics` de Wagtail raspado por Prometheus cada `5s`/`10s`/`15s` en `cdps-g<NUM>-core` y visualizado en Grafana (`cdps_db_up`, `cdps_db_latency_ms`, `cdps_http_requests_total`).
  - Timeout aguas arriba (`E4`, opcional): `TTFT <= T_max` (`4.0–6.0 s`) → `Timeout_Graceful` sin afectar a Wagtail.

## 2. Estados discretos y transiciones

| Estado | Precondición | Transición permitida | Postcondición esperada |
| :--- | :--- | :--- | :--- |
| `UNINITIALIZED` | Namespace inexistente | `define` | Recursos declarativos creados (sin tráfico externo activo). |
| `DEFINED` | Recursos aplicados | `start` | `n` réplicas `Ready` y endpoint balanceador operativo. |
| `RUNNING` | `n_healthy >= 1` | `kill_pod / fault` | Degradación acotada; reconciliación automática hacia `n`. |
| `RUNNING` | Solicitud de parada | `stop` | Réplicas escaladas a `0`; configuración/metadatos intactos. |
| `STOPPED / RUNNING` | Desmantelamiento | `undefine` | Todos los recursos y el namespace eliminados sin residuos. |

## 3. Invariantes formales (contratos verificables)

Escribir al menos un invariante principal y un invariante de seguridad/degradación usando lógica o ecuaciones precisas:

- **Invariante 1 (Disponibilidad en `E2`):**
  ```text
  Availability(t) = 200 OK  ∀t ∈ [eviction, recovery]  sujeto a n_healthy >= 1
  ```
- **Invariante 2 (Observabilidad y resiliencia en `E3`):**
  ```text
  Prometheus(wagtail:8000/metrics) == UP  ∧  (Fallo Eje B ⇒ reflejo en Grafana + recuperación automática sin reiniciar Wagtail)
  ```
- **Invariante 3 (Degradación controlada en `E4`, opcional):**
  ```text
  TTFT > T_max  ⇒  UI_State == Timeout_Graceful  ∧  Wagtail(/cdps-status) == 200 OK
  ```

## 4. Análisis de modos de fallo (`[FALSIFIED_BY]` / `[TENSION]`)

| Dependencia / Recurso | Escenario de fallo | Qué podría romper el invariante | Mitigación declarativa exigida | Señal de telemetría |
| :--- | :--- | :--- | :--- | :--- |
| Pod Wagtail (`E2`) | `kubectl delete pod` abrupto | Peticiones enrutadas a Pod muerto (`502/503`). | `readinessProbe` + `preStop` + poda de `EndpointSlice`. | Tasa HTTP 5xx, latencia en Grafana. |
| Carga / BD / Update (`E3`) | Carga + caída de Pod, parada de PostgreSQL o *rolling update* | Pérdida de visibilidad o reinicios en cascada de Wagtail. | Separar `livenessProbe` (`/cdps-live`) de `readinessProbe` + `rollingUpdate` + Prometheus/Grafana sobre `/metrics`. | `cdps_db_up`, `cdps_db_latency_ms`, `rate(cdps_http_requests_total[1m])`. |
| Motor LLM (`E4` opc.) | Prompt largo / latencia alta | Bloqueo indefinido del portal editorial. | `readinessProbe` + `TTFT <= T_max` (`Timeout_Graceful`). | Código HTTP degradado, cabecera `X-CDPS-LLM-Team`. |

## 5. Revisión del diseño previo (Paso 0)

- [ ] Escrito y comiteado **antes** de pedir código a ningún LLM.
- [ ] Validado en papel por todos los miembros del equipo.
- **Revisado por (docente):** `________________` | **Fecha:** `____-__-__`
