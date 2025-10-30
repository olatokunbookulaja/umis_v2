from __future__ import annotations

import json

from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _

from payments.models import Payment, Invoice
from payments.services.gateways import (
    paystack_verify_signature,
    flutterwave_verify_header,
    stripe_construct_event,
    paystack_verify_transaction,
    flutterwave_verify_reference,
    stripe_retrieve_session,
)


def _render_return(request: HttpRequest, *, title: str, ok: bool, reference: str | None = None):
    ctx = {"title": title, "ok": ok, "reference": reference}
    return render(request, "payments/return.html", ctx)


def paystack_return(request: HttpRequest) -> HttpResponse:
    ref = request.GET.get("reference") or request.GET.get("ref")
    if not ref:
        return _render_return(request, title="Paystack", ok=False)
    # Try verify immediately
    ok = paystack_verify_transaction(ref)
    inv = Invoice.objects.filter(reference__iexact=ref).first()
    if ok and inv and inv.status != Invoice.Status.PAID:
        pay = Payment.objects.filter(invoice=inv, gateway=Payment.Gateway.PAYSTACK).order_by("-created_at").first()
        if pay:
            from payments.views.webhooks import _mark_success  # local import to reuse logic
            _mark_success(pay)
    if inv:
        messages.info(request, _("Payment processing for %(ref)s"), {"ref": ref})
        return redirect("payments:invoice_pdf", reference=inv.reference)
    return _render_return(request, title="Paystack", ok=ok, reference=ref)


def flutterwave_return(request: HttpRequest) -> HttpResponse:
    ref = request.GET.get("tx_ref") or request.GET.get("txref")
    status = request.GET.get("status")
    ok = (status or "").lower() in {"success", "successful"} or (flutterwave_verify_reference(ref or ""))
    inv = Invoice.objects.filter(reference__iexact=ref).first() if ref else None
    if inv and ok:
        messages.info(request, _("Payment processing for %(ref)s"), {"ref": ref})
        return redirect("payments:invoice_pdf", reference=inv.reference)
    return _render_return(request, title="Flutterwave", ok=ok, reference=ref)


def stripe_return(request: HttpRequest) -> HttpResponse:
    # Optional: client_ref not always sent back; try session_id
    session_id = request.GET.get("session_id") or request.GET.get("session")
    ok = False
    if session_id:
        sess = stripe_retrieve_session(session_id)
        ok = bool(sess and getattr(sess, "payment_status", None) == "paid")
    ref = request.GET.get("ref") or request.GET.get("reference")
    inv = Invoice.objects.filter(reference__iexact=ref).first() if ref else None
    if inv:
        return redirect("payments:invoice_pdf", reference=inv.reference)
    return _render_return(request, title="Stripe", ok=ok, reference=ref)
