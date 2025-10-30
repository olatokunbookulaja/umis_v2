from django.apps import AppConfig


class CommunicationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "communications"

    def ready(self):
        try:
            from core.models.search import register, ModelSpec
            from communications.models import Post, Event
            register(ModelSpec(model=Post, title_field="title", body_field="body"))
            register(ModelSpec(model=Event, title_field="title", body_field="description"))
        except Exception:
            pass
