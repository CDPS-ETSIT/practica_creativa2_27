"""Rutas base de Wagtail, /cdps-status, /cdps-live, /metrics y alias de readiness."""

from django.conf import settings
from django.urls import include, path
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

from cdps_cms.views import cdps_liveness, cdps_metrics, cdps_status

urlpatterns = [
    path("cdps-status", cdps_status, name="cdps_status"),
    path("cdps-live", cdps_liveness, name="cdps_liveness"),
    path("metrics", cdps_metrics, name="cdps_metrics"),
]

# En E2 cada equipo expone su alias personalizado (ej. CDPS_READINESS_ALIAS=health-g07)
if settings.CDPS_READINESS_ALIAS:
    urlpatterns.append(
        path(settings.CDPS_READINESS_ALIAS, cdps_status, name="cdps_readiness_alias")
    )

urlpatterns += [
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("", include(wagtail_urls)),
]
