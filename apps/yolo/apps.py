from django.apps import AppConfig


class YoloConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.yolo"
    verbose_name = "Safety monitor"

    def ready(self):
        from . import signals
