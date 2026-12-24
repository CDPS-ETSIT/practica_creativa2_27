# Evidencias de telemetría (`telemetry/`)

Incluir en esta carpeta (sin credenciales ni datos personales):
1. Logs generados por `bash harness.test` (`chaos_<ESCENARIO>_<TIMESTAMP>.log`).
2. Consultas PromQL exportadas (`prometheus_queries.txt`) mostrando tasa de errores, latencia p95 y consumo de memoria/CPU antes, durante y después de la inyección de caos.
3. Capturas o JSON de dashboards de Grafana y trazas OpenTelemetry que evidencien el instante exacto del fallo y la recuperación automática.
4. `self_report.yaml` cumplimentado para ambas fases (`v1_VM` y `v2_K8s`).
