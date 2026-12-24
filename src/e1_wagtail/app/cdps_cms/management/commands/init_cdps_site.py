"""Comando idempotente para fijar el título del Site por defecto de Wagtail."""

from __future__ import annotations

from django.conf import settings
from django.core.management.base import BaseCommand
from wagtail.models import Site


class Command(BaseCommand):
    help = "Inicializa de forma idempotente el nombre del Site por defecto de Wagtail."

    def handle(self, *args, **options) -> None:
        site = Site.objects.filter(is_default_site=True).first()
        if site is None:
            self.stdout.write(self.style.WARNING("No existe Site por defecto aún."))
            return

        target_name = settings.CDPS_SITE_TITLE
        if site.site_name != target_name:
            site.site_name = target_name
            site.save(update_fields=["site_name"])
            self.stdout.write(self.style.SUCCESS(f"Site actualizado a: {target_name}"))
        else:
            self.stdout.write(f"Site ya configurado: {target_name}")
