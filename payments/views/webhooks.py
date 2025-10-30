from __future__ import annotations

import json
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from payments.models import Payment, Invoice
from payments.services.gateways import (
    paystack_verify_signature,
    flutterwave_verify_header,
    stripe_construct_event,
)
from payments.services.notify import email_invoice_pdf


def _mark_success(payment: Payment) -> None:
    payment.status = Payment.Status.SUCCESS
    payment.save(update_fields=["status", "updated_at"])
    inv = payment.invoice
    if inv.status != Invoice.Status.PAID:
        inv.status = Invoice.Status.PAID
        inv.save(update_fields=["status", "updated_at"])
        # Best-effort email with PDF receipt
        try:
            email_invoice_pdf(inv)
        except Exception:
            pass


@csrf_exempt
@require_POST
def paystack_webhook(request: HttpRequest) -> HttpResponse:
    sig = request.headers.get("X-Paystack-Signature", "")
    body = request.body
    if not paystack_verify_signature(body, sig):
        return JsonResponse({"ok": False, "error": "invalid_signature"}, status=400)
    try:
        payload = json.loads(body.decode("utf-8"))
    except Exception:
        return JsonResponse({"ok": False, "error": "invalid_json"}, status=400)
    data = payload.get("data", {})
    status = data.get("status")
    reference = data.get("reference") or data.get("ref")
    if status == "success" and reference:
        pay = Payment.objects.filter(provider_ref=reference).first() or Payment.objects.filter(invoice__reference__iexact=reference).first()
        if pay:
            _mark_success(pay)
    return JsonResponse({"ok": True})


@csrf_exempt
@require_POST
def flutterwave_webhook(request: HttpRequest) -> HttpResponse:
    header = request.headers.get("verif-hash", "")
    if not flutterwave_verify_header(header):
        return JsonResponse({"ok": False, "error": "invalid_signature"}, status=400)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"ok": False, "error": "invalid_json"}, status=400)
    data = payload.get("data", {})
    status = data.get("status")
    tx_ref = data.get("tx_ref")
    if status in {"successful", "success"} and tx_ref:
        pay = Payment.objects.filter(provider_ref=tx_ref).first() or Payment.objects.filter(invoice__reference__iexact=tx_ref).first()
        if pay:
            _mark_success(pay)
    return JsonResponse({"ok": True})


@csrf_exempt
@require_POST
def stripe_webhook(request: HttpRequest) -> HttpResponse:
    event = stripe_construct_event(request.body, request.headers.get("Stripe-Signature", ""))
    if not event:
        return JsonResponse({"ok": False, "error": "invalid_event"}, status=400)
    if event.get("type") == "checkout.session.completed":
        session = event.get("data", {}).get("object", {})
        sid = session.get("id")
        if sid:
            pay = Payment.objects.filter(provider_ref=sid).first()
            if pay:
                _mark_success(pay)
    return JsonResponse({"ok": True})
