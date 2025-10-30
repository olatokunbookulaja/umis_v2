from __future__ import annotations

from decimal import Decimal
from django.db import models
from django.utils.translation import gettext_lazy as _

try:
    from .invoice import Invoice  # type: ignore
except Exception:
    Invoice = None  # type: ignore


class Payment(models.Model):
    class Status(models.TextChoices):
        INITIATED = "INITIATED", _("Initiated")
        SUCCESS = "SUCCESS", _("Success")
        FAILED = "FAILED", _("Failed")

    class Gateway(models.TextChoices):
        PAYSTACK = "paystack", _("Paystack")
        FLUTTERWAVE = "flutterwave", _("Flutterwave")
        STRIPE = "stripe", _("Stripe")
        SIMULATED = "sim", _("Simulated")

    if Invoice is not None:
        invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments")
    else:
        invoice = models.ForeignKey("payments.Invoice", on_delete=models.PROTECT, related_name="+")  # type: ignore

    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=8, default="NGN")
    gateway = models.CharField(max_length=16, choices=Gateway.choices, default=Gateway.SIMULATED)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.INITIATED)
    provider_ref = models.CharField(max_length=64, blank=True)
    meta = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.gateway}:{self.status} {self.currency}{self.amount}"

