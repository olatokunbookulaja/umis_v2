from django.apps import AppConfig


class Service_deskConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "service_desk"

    def ready(self):
        try:
            from .signals import notify_signals  # noqa: F401
        except Exception:
            pass
