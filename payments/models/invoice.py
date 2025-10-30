from __future__ import annotations

from decimal import Decimal
from django.conf import settings
from django.db import models
from django.db.models.functions import Lower
from django.db.models import UniqueConstraint
from django.utils.translation import gettext_lazy as _


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", _("Draft")
        ISSUED = "ISSUED", _("Issued")
        PAID = "PAID", _("Paid")
        VOID = "VOID", _("Void")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="invoices")
    reference = models.CharField(max_length=24, unique=True)
    currency = models.CharField(max_length=8, default="NGN")
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    issued_at = models.DateTimeField(null=True, blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    meta = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            UniqueConstraint(Lower("reference"), name="uniq_invoice_reference_ci"),
        ]
        indexes = [
            models.Index("status", name="idx_invoice_status"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"INV-{self.reference} {self.currency}{self.amount}"

