from django.apps import AppConfig


class AdmissionsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "admissions"

    def ready(self):
        try:
            from core.models.search import register, ModelSpec
            from admissions.models import AdmissionCycle, Application
            register(ModelSpec(model=AdmissionCycle, title_field="title", body_field="description"))
            register(ModelSpec(model=Application, title_field="reference"))
        except Exception:
            pass
        # Register signals
        try:
            from .signals import review_signals  # noqa: F401
        except Exception:
            pass
