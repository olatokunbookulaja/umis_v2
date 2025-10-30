from __future__ import annotations

from decimal import Decimal

from django.conf import settings
from django.http import HttpRequest, JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods

from payments.models import Invoice, Payment
from payments.services.gateways import (
    simulate_payment,
    paystack_initialize,
    flutterwave_initialize,
    stripe_create_checkout,
)


@require_http_methods(["POST"])  # JSON-only minimal stub for now
def initiate_payment(request: HttpRequest) -> HttpResponse:
    ref = (request.POST.get("reference") or request.GET.get("reference") or "").strip()
    if not ref:
        return JsonResponse({"error": "missing_reference"}, status=400)

    invoice = get_object_or_404(Invoice, reference__iexact=ref)

    gateway = (request.POST.get("gateway") or request.GET.get("gateway") or "sim").lower()

    # Create a payment row
    p = Payment.objects.create(
        invoice=invoice,
        amount=invoice.amount,
        currency=invoice.currency,
        gateway=gateway if gateway in Payment.Gateway.values else Payment.Gateway.SIMULATED,
    )

    # Simulation mode short-circuit
    if gateway == Payment.Gateway.SIMULATED or getattr(settings, "PAYMENTS_GATEWAY_SIMULATION_MODE", True):
        res = simulate_payment(p)
        if res.ok:
            p.status = Payment.Status.SUCCESS
            p.provider_ref = res.provider_ref or "SIM"
            p.save(update_fields=["status", "provider_ref", "updated_at"])
            invoice.status = Invoice.Status.PAID
            invoice.save(update_fields=["status", "updated_at"])
            # Fire-and-forget email via webhook path as well, but try here for quick feedback
            try:
                from payments.services.notify import email_invoice_pdf
                email_invoice_pdf(invoice)
            except Exception:
                pass
            return JsonResponse({"ok": True, "reference": invoice.reference, "payment_id": p.pk})
        else:
            p.status = Payment.Status.FAILED
            p.save(update_fields=["status", "updated_at"])
            return JsonResponse({"ok": False, "error": res.error or "simulation_failed"}, status=400)

    redirect_url = None
    if gateway == Payment.Gateway.PAYSTACK:
        cb = getattr(settings, "PAY_CALLBACK_BASE", "/") + f"paystack/"
        res = paystack_initialize(invoice, callback_url=cb)
        if res.ok:
            p.provider_ref = res.provider_ref or invoice.reference
            p.save(update_fields=["provider_ref", "updated_at"])
            redirect_url = res.error  # authorization_url returned in error field to avoid breaking dataclass
        else:
            # record error
            meta = p.meta or {}
            meta["error"] = res.error
            p.meta = meta
            p.status = Payment.Status.FAILED
            p.save(update_fields=["status", "meta", "updated_at"])
            return JsonResponse({"ok": False, "error": res.error or "paystack_failed"}, status=400)
    elif gateway == Payment.Gateway.FLUTTERWAVE:
        cb = getattr(settings, "PAY_CALLBACK_BASE", "/") + f"flutterwave/"
        res = flutterwave_initialize(invoice, callback_url=cb)
        if res.ok:
            p.provider_ref = res.provider_ref or invoice.reference
            p.save(update_fields=["provider_ref", "updated_at"])
            redirect_url = res.error  # link
        else:
            meta = p.meta or {}
            meta["error"] = res.error
            p.meta = meta
            p.status = Payment.Status.FAILED
            p.save(update_fields=["status", "meta", "updated_at"])
            return JsonResponse({"ok": False, "error": res.error or "flutterwave_failed"}, status=400)
    elif gateway == Payment.Gateway.STRIPE:
        # Use STRIPE_RETURN_URL setting as base
        succ = getattr(settings, "STRIPE_RETURN_URL", "/payments/return/stripe/")
        cancel = succ  # keep simple
        res = stripe_create_checkout(invoice, success_url=succ, cancel_url=cancel)
        if res.ok:
            p.provider_ref = res.provider_ref or ""
            p.save(update_fields=["provider_ref", "updated_at"])
            redirect_url = res.error  # session.url
        else:
            meta = p.meta or {}
            meta["error"] = res.error
            p.meta = meta
            p.status = Payment.Status.FAILED
            p.save(update_fields=["status", "meta", "updated_at"])
            return JsonResponse({"ok": False, "error": res.error or "stripe_failed"}, status=400)

    return JsonResponse({"ok": True, "payment_id": p.pk, "redirect": redirect_url})


def initiate_test_page(request: HttpRequest) -> HttpResponse:
    """
    Minimal HTML page to manually initiate a payment during development/testing.
    Submits to the JSON endpoint and redirects if a provider URL is returned.
    """
    ref = (request.GET.get("reference") or "").strip()
    ctx = {"reference": ref}
    return render(request, "payments/init.html", ctx)
