# core/management/commands/rebuild_search_index.py
from django.core.management.base import BaseCommand
from django.contrib.contenttypes.models import ContentType
from core.models.search import SearchIndex, _REGISTRY
from core.signals.search_index_signals import _update_index_for_instance

class Command(BaseCommand):
    help = "Rebuild SearchIndex for all registered models"

    def handle(self, *args, **options):
        self.stdout.write("Rebuilding SearchIndex…")
        SearchIndex.objects.all().delete()
        for key, spec in _REGISTRY.items():
            qs = spec.model.objects.all().only("pk")
            count = 0
            for obj in qs.iterator():
                _update_index_for_instance(obj, spec=spec)
                count += 1
            self.stdout.write(f"{key}: {count} indexed")
        self.stdout.write(self.style.SUCCESS("Done."))
