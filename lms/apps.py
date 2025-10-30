from django.apps import AppConfig


class LmsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "lms"
    def ready(self):
        try:
            from core.models.search import register, ModelSpec
            from lms.models import Assignment
            register(ModelSpec(model=Assignment, title_field="title"))
        except Exception:
            pass
