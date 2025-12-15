from django.apps import AppConfig
import os

class ChatConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'chat'

    def ready(self):
        # Only run scheduler in the main process to avoid duplicates
        if os.environ.get('RUN_MAIN'):
            from .tasks import start_scheduler
            start_scheduler()