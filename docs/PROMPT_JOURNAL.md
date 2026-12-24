# Diario de Auditoría de Prompts (`PROMPT_JOURNAL.md`) — `TEAM-XX`

> Registrad aquí cada interacción relevante con un LLM como si fuera un registro de compilación. **No se penaliza usar IA; se penaliza aceptarla sin restricciones ni verificación.**

## Resumen acumulado (actualizar antes de la entrega)

- **Revisiones de `spec.md`:** `0`
- **Total de iteraciones de prompt:** `0`
- **Fallos de compilación/despliegue detectados:** `0`
- **Alucinaciones o bugs del modelo interceptados:** `0`

---

## Plantilla de entrada (`PJ-01`, `PJ-02`, ...)

### `PJ-01` — [Título breve de la tarea]
- **Fecha / Fase:** `YYYY-MM-DD` | `[v1_VM | v2_K8s]`
- **Modelo / Herramienta:** `[nombre y versión del LLM]`
- **Artefacto objetivo:** `[ej. src/manifests/deployment.yaml | src/lib_k8s.py]`
- **Invariante o RQ de `spec.md` asociado:** `[ej. S1-RQ2 / Invariante 1]`

**Prompt enviado (extracto fiel con restricciones):**
```text
Actúa como ingeniero de sistemas Kubernetes. Genera únicamente el manifiesto YAML
declarativo para nginx:alpine con ConfigMap y Downward API.
Restricciones obligatorias:
- Sin Helm.
- Incluir readinessProbe y preStop para evitar HTTP 502/503 al eliminar Pods.
- No usar privilegios root (runAsNonRoot cuando aplique) ni hostNetwork.
```

**Evaluación crítica de la salida:**
- **¿Compiló / desplegó a la primera?** `[YES | NO]`
- **Alucinación, omisión o patrón sobre-complejo detectado:** `[ej. Usó API deprecated extensions/v1beta1 o no configuró liveness/readiness correctamente; añadió anotaciones que no sabemos explicar].`
- **Corrección / refinamiento de restricción aplicado en el siguiente prompt (o manualmente):** `[ej. Se exigió apps/v1, se fijó initialDelaySeconds y se añadió test de borrado en harness.test].`
- **Resultado tras verificación:** `[PASS | FAIL -> ver PJ-02]`
