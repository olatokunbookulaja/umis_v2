from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _


class DocumentTemplate(models.Model):
    class DocType(models.TextChoices):
        INVOICE = "INVOICE", _("Invoice")
        RECEIPT = "RECEIPT", _("Receipt")
        TRANSCRIPT = "TRANSCRIPT", _("Transcript")
        GENERIC = "GENERIC", _("Generic")

    name = models.CharField(max_length=160)
    code = models.CharField(max_length=32, unique=True)
    type = models.CharField(max_length=16, choices=DocType.choices, default=DocType.GENERIC)
    config = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.name} ({self.code})"

