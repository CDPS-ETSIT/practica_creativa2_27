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
  - Cotas de recursos y aislamiento de BD (`E3`): `resources.requests/limits` en Wagtail y PostgreSQL, `ResourceQuota`/`LimitRange` en `cdps-g<NUM>-core`, `NetworkPolicy` `allow-wagtail-to-postgres` sobre TCP `5432` y métricas en `/metrics` para Prometheus/Grafana.
  - Timeout aguas arriba + cgroup (`E4`, opcional): `TTFT <= T_max` (`4.0–6.0 s`), `resources.limits.memory = <valor>`, `resources.limits.cpu = <valor>`.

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
- **Invariante 2 (Contención de recursos y aislamiento de BD en `E3`):**
  ```text
  CPU_pod(t) <= Limit_cpu  ∧  Mem_pod(t) <= Limit_mem  ∀t
  ∧  Ingress(postgres:5432) permitido ⇔ pod_label == app:wagtail ∧ namespace == cdps-gXX-core
  ```
- **Invariante 3 (Observabilidad en `E3` / contención LLM en `E4`):**
  ```text
  Todo fallo inyectado (carga, corte de NetworkPolicy a BD o caída de Pod) se refleja en /metrics + Prometheus/Grafana y se recupera sin reiniciar Pods.
  ```

## 4. Análisis de modos de fallo (`[FALSIFIED_BY]` / `[TENSION]`)

| Dependencia / Recurso | Escenario de fallo | Qué podría romper el invariante | Mitigación declarativa exigida | Señal de telemetría |
| :--- | :--- | :--- | :--- | :--- |
| Pod Wagtail (`E2`) | `kubectl delete pod` abrupto | Peticiones enrutadas a Pod muerto (`502/503`). | `readinessProbe` + `preStop` + poda de `EndpointSlice`. | Tasa HTTP 5xx, latencia p95 en Grafana. |
| Recursos / Red a BD (`E3`) | Carga sostenida o corte de `NetworkPolicy` a `postgres:5432` | Vecino ruidoso (OOM del nodo) o acceso indebido a BD. | `resources.limits`, `ResourceQuota`/`LimitRange`, `NetworkPolicy` *Default-Deny* + `allow-wagtail-to-postgres`. | CPU/RAM vs. límite en Grafana, `cdps_db_up`, `/cdps-status` `503`. |
| Motor LLM (`E4` opc.) | Prompt largo / concurrencia | OOM del nodo o bloqueo indefinido. | `resources.limits` + `NetworkPolicy` + `TTFT <= T_max` (`Timeout_Graceful`). | `kubectl top pod`, uso RAM *cgroup*. |

## 5. Revisión del diseño previo (Paso 0)

- [ ] Escrito y comiteado **antes** de pedir código a ningún LLM.
- [ ] Validado en papel por todos los miembros del equipo.
- **Revisado por (docente):** `________________` | **Fecha:** `____-__-__`
