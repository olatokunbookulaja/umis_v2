from __future__ import annotations

from django.shortcuts import get_object_or_404, render
from django.http import HttpRequest, HttpResponse
from django.utils.translation import gettext as _

from payments.models import Invoice


def verify_receipt(request: HttpRequest, reference: str) -> HttpResponse:
    inv = get_object_or_404(Invoice, reference__iexact=reference)
    ctx = {
        "invoice": inv,
        "is_valid": inv.status == Invoice.Status.PAID,
    }
    return render(request, "payments/verify.html", ctx)

