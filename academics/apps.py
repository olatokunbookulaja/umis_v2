from django.apps import AppConfig


class AcademicsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "academics"

    def ready(self):
        # Register models for global search
        try:
            from core.models.search import register, ModelSpec
            from academics.models import Program, Course
            register(ModelSpec(model=Program, title_field="name", body_field="description"))
            register(ModelSpec(model=Course, title_field="title", body_field="outline"))
        except Exception:
            pass
