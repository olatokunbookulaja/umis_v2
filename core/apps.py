# core/apps.py
from __future__ import annotations
from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"

    def ready(self):
        # Register default models for search (safe, guarded inside function)
        from core.models.search import try_register_defaults
        try_register_defaults()

        # Import signals so receivers are registered
        from .signals import search_index_signals  # noqa: F401