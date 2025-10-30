from __future__ import annotations

from django.http import HttpRequest, HttpResponse, Http404
from django.shortcuts import get_object_or_404

from payments.models import Invoice
from documents.services.reporting import render_simple_pdf


def invoice_pdf(request: HttpRequest, reference: str) -> HttpResponse:
    inv = get_object_or_404(Invoice, reference__iexact=reference)
    lines = [
        f"Invoice: {inv.reference}",
        f"User ID: {inv.user_id}",
        f"Amount: {inv.currency} {inv.amount}",
        f"Status: {inv.status}",
    ]
    pdf_bytes = render_simple_pdf(title=f"Invoice {inv.reference}", content_lines=lines)
    resp = HttpResponse(pdf_bytes, content_type="application/pdf")
    resp["Content-Disposition"] = f"inline; filename=invoice-{inv.reference}.pdf"
    return resp

