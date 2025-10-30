from __future__ import annotations

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from payments.models import Invoice
from payments.services.reminders import email_unpaid_reminder


class Command(BaseCommand):
    help = "Send unpaid invoice reminders. Use --days to target invoices older than N days."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=7, help="Minimum age (days) before reminding")

    def handle(self, *args, **options):
        days = options["days"]
        cutoff = timezone.now() - timedelta(days=days)
        qs = Invoice.objects.exclude(status=Invoice.Status.PAID).filter(created_at__lte=cutoff)
        total = qs.count()
        sent = 0
        for inv in qs.iterator():
            try:
                if email_unpaid_reminder(inv):
                    sent += 1
            except Exception:
                continue
        self.stdout.write(self.style.SUCCESS(f"Processed {total} invoices; sent {sent} reminder(s)."))

