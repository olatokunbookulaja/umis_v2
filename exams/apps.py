from django.apps import AppConfig


class ExamsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "exams"
    def ready(self):
        try:
            from core.models.search import register, ModelSpec
            from exams.models import Exam
            register(ModelSpec(model=Exam, title_field="title"))
        except Exception:
            pass
