"""Vistas de diagnóstico (/cdps-status, /cdps-live, /metrics) y middleware X-CDPS-Team."""

from __future__ import annotations

from collections import Counter
import socket
import threading
import time
from datetime import datetime, timezone
from typing import Callable

from django.conf import settings
from django.db import DatabaseError, connection
from django.http import HttpRequest, HttpResponse, JsonResponse
import wagtail

_METRICS_LOCK = threading.Lock()
_HTTP_STATUS_COUNTS: Counter[str] = Counter()
_DB_CHECK_COUNTS: Counter[str] = Counter()


class CDPSTeamHeaderMiddleware:
    """Inyecta la cabecera global X-CDPS-Team y contabiliza respuestas HTTP para /metrics."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        response["X-CDPS-Team"] = f"{settings.CDPS_TEAM_ID}-{settings.CDPS_TEAM_HASH}"
        if request.path != "/metrics":
            with _METRICS_LOCK:
                _HTTP_STATUS_COUNTS[str(response.status_code)] += 1
        return response


def cdps_liveness(_request: HttpRequest) -> JsonResponse:
    """Sonda liveness ligera (no depende de PostgreSQL para evitar reinicios en cascada)."""
    return JsonResponse(
        {
            "status": "alive",
            "team_id": settings.CDPS_TEAM_ID,
            "hostname": socket.gethostname(),
        },
        status=200,
    )


def cdps_status(_request: HttpRequest) -> JsonResponse:
    """
    Endpoint /cdps-status (Invariante I4):
    Ejecuta SELECT 1 real contra PostgreSQL (connect_timeout=2s en DATABASES)
    y devuelve HTTP 200 (db_status='ok') o HTTP 503 (db_status='error').
    """
    start = time.perf_counter()
    db_status = "ok"
    db_latency_ms: float | None = None
    http_status = 200

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        db_latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
    except (DatabaseError, OSError):
        db_status = "error"
        db_latency_ms = None
        http_status = 503

    with _METRICS_LOCK:
        _DB_CHECK_COUNTS[db_status] += 1

    payload = {
        "team_id": settings.CDPS_TEAM_ID,
        "team_hash": settings.CDPS_TEAM_HASH,
        "stage": settings.CDPS_STAGE,
        "hostname": socket.gethostname(),
        "db_status": db_status,
        "db_latency_ms": db_latency_ms,
        "wagtail_version": wagtail.__version__,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    response = JsonResponse(payload, status=http_status)
    response["Cache-Control"] = "no-store"
    return response


def cdps_metrics(_request: HttpRequest) -> HttpResponse:
    """
    Endpoint /metrics en formato Prometheus (E3 Observabilidad).
    Expone estado real de PostgreSQL (cdps_db_up), latencia de SELECT 1 y
    contadores HTTP por código de respuesta sin dependencias externas.
    """
    start = time.perf_counter()
    db_up = 1
    db_latency_ms = 0.0
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        db_latency_ms = round((time.perf_counter() - start) * 1000.0, 2)
    except (DatabaseError, OSError):
        db_up = 0
        db_latency_ms = -1.0

    team = settings.CDPS_TEAM_ID
    pod = socket.gethostname()
    with _METRICS_LOCK:
        status_snapshot = dict(_HTTP_STATUS_COUNTS)
        db_snapshot = dict(_DB_CHECK_COUNTS)

    lines = [
        "# HELP cdps_db_up Disponibilidad de PostgreSQL (1=ok, 0=error).",
        "# TYPE cdps_db_up gauge",
        f'cdps_db_up{{team="{team}",pod="{pod}"}} {db_up}',
        "# HELP cdps_db_latency_ms Latencia de SELECT 1 contra PostgreSQL en milisegundos.",
        "# TYPE cdps_db_latency_ms gauge",
        f'cdps_db_latency_ms{{team="{team}",pod="{pod}"}} {db_latency_ms}',
        "# HELP cdps_http_requests_total Total de peticiones HTTP atendidas por código de estado.",
        "# TYPE cdps_http_requests_total counter",
    ]
    for code, count in sorted(status_snapshot.items()):
        lines.append(f'cdps_http_requests_total{{team="{team}",pod="{pod}",status="{code}"}} {count}')
    lines.extend([
        "# HELP cdps_status_checks_total Comprobaciones ejecutadas en /cdps-status por resultado.",
        "# TYPE cdps_status_checks_total counter",
    ])
    for result, count in sorted(db_snapshot.items()):
        lines.append(f'cdps_status_checks_total{{team="{team}",pod="{pod}",result="{result}"}} {count}')

    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; version=0.0.4; charset=utf-8")
