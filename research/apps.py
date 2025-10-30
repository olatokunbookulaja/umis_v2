from django.apps import AppConfig


class ResearchConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "research"

    def ready(self):
        # Register search models (guarded)
        try:
            from core.models.search import register, ModelSpec
            from research.models import Project, Publication
            register(ModelSpec(model=Project, title_field="title"))
            register(ModelSpec(model=Publication, title_field="title"))
        except Exception:
            pass
