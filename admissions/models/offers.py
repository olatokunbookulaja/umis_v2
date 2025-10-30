from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _

try:
    from .application import Application  # type: ignore
except Exception:
    Application = None  # type: ignore


class AdmissionOffer(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", _("Pending")
        ACCEPTED = "ACCEPTED", _("Accepted")
        REJECTED = "REJECTED", _("Rejected")
        DEFERRED = "DEFERRED", _("Deferred")

    if Application is not None:
        application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name="offer")
    else:
        application = models.OneToOneField("admissions.Application", on_delete=models.CASCADE, related_name="+")  # type: ignore

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    offer_text = models.TextField(blank=True)
    offered_on = models.DateTimeField(auto_now_add=True)
    responded_on = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"Offer for {getattr(self.application, 'reference', 'app')} — {self.status}"

