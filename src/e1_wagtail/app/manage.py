#!/usr/bin/env python3
"""Punto de entrada estándar de Django/Wagtail para la práctica CDPS-PRAXIS."""

import os
import sys


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cdps_cms.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
