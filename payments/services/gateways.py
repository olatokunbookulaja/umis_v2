from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import logging

import hmac
import hashlib
import json
from decimal import Decimal

import requests
from django.conf import settings

from payments.models import Payment, Invoice

logger = logging.getLogger("payments.gateways")


@dataclass
class GatewayResult:
    ok: bool
    provider_ref: Optional[str] = None
    error: Optional[str] = None


def simulate_payment(payment: Payment) -> GatewayResult:
    if not getattr(settings, "PAYMENTS_GATEWAY_SIMULATION_MODE", True):
        return GatewayResult(ok=False, error="Simulation disabled")
    # simple deterministic simulated ref
    ref = f"SIM-{payment.pk or 'NEW'}"
    return GatewayResult(ok=True, provider_ref=ref)


# -------------------------- Paystack --------------------------
def paystack_initialize(invoice: Invoice, *, callback_url: str) -> GatewayResult:
    secret = getattr(settings, "PAYSTACK_SECRET_KEY", "")
    init_url = getattr(settings, "PAYSTACK_INIT_URL", "")
    if not secret or not init_url:
        return GatewayResult(ok=False, error="paystack_not_configured")

    headers = {
        "Authorization": f"Bearer {secret}",
        "Content-Type": "application/json",
    }
    amount_kobo = int(Decimal(invoice.amount) * 100)
    payload = {
        "email": getattr(invoice.user, "email", ""),
        "amount": amount_kobo,
        "reference": invoice.reference,
        "callback_url": callback_url,
    }
    try:
        resp = requests.post(init_url, headers=headers, json=payload, timeout=(
            getattr(settings, "FINANCE_HTTP_CONNECT_TIMEOUT", 6.0),
            getattr(settings, "FINANCE_HTTP_READ_TIMEOUT", 20.0),
        ))
        data = resp.json()
        if resp.status_code == 200 and data.get("status") is True:
            auth_url = data.get("data", {}).get("authorization_url")
            ref = data.get("data", {}).get("reference") or invoice.reference
            return GatewayResult(ok=True, provider_ref=ref or invoice.reference, error=auth_url)
        return GatewayResult(ok=False, error=str(data))
    except Exception as e:
        logger.exception("Paystack init failed for %s: %s", invoice.reference, e)
        return GatewayResult(ok=False, error=str(e))


def paystack_verify_signature(raw_body: bytes, signature: str) -> bool:
    secret = getattr(settings, "PAYSTACK_SECRET_KEY", "")
    if not secret or not signature:
        return False
    digest = hmac.new(secret.encode(), raw_body, hashlib.sha512).hexdigest()
    return hmac.compare_digest(digest, signature)


def paystack_verify_transaction(reference: str) -> bool:
    secret = getattr(settings, "PAYSTACK_SECRET_KEY", "")
    if not secret or not reference:
        return False
    url = f"https://api.paystack.co/transaction/verify/{reference}"
    headers = {"Authorization": f"Bearer {secret}"}
    try:
        resp = requests.get(url, headers=headers, timeout=(
            getattr(settings, "FINANCE_HTTP_CONNECT_TIMEOUT", 6.0),
            getattr(settings, "FINANCE_HTTP_READ_TIMEOUT", 20.0),
        ))
        data = resp.json()
        return data.get("status") is True and data.get("data", {}).get("status") == "success"
    except Exception as e:
        logger.exception("Paystack verify failed for %s: %s", reference, e)
        return False


# ------------------------ Flutterwave ------------------------
def flutterwave_initialize(invoice: Invoice, *, callback_url: str) -> GatewayResult:
    secret = getattr(settings, "FLUTTERWAVE_SECRET_KEY", "")
    init_url = getattr(settings, "FLW_INIT_URL", "")
    if not secret or not init_url:
        return GatewayResult(ok=False, error="flutterwave_not_configured")

    headers = {
        "Authorization": f"Bearer {secret}",
        "Content-Type": "application/json",
    }
    payload = {
        "tx_ref": invoice.reference,
        "amount": str(invoice.amount),
        "currency": invoice.currency,
        "redirect_url": callback_url,
        "customer": {
            "email": getattr(invoice.user, "email", ""),
        },
    }
    try:
        resp = requests.post(init_url, headers=headers, json=payload, timeout=(
            getattr(settings, "FINANCE_HTTP_CONNECT_TIMEOUT", 6.0),
            getattr(settings, "FINANCE_HTTP_READ_TIMEOUT", 20.0),
        ))
        data = resp.json()
        if resp.status_code in (200, 201) and data.get("status") == "success":
            link = data.get("data", {}).get("link")
            return GatewayResult(ok=True, provider_ref=invoice.reference, error=link)
        return GatewayResult(ok=False, error=str(data))
    except Exception as e:
        logger.exception("Flutterwave init failed for %s: %s", invoice.reference, e)
        return GatewayResult(ok=False, error=str(e))


def flutterwave_verify_header(header_hash: str) -> bool:
    secret = getattr(settings, "FLW_WEBHOOK_SECRET", "")
    if not secret or not header_hash:
        return False
    return secret == header_hash


def flutterwave_verify_reference(tx_ref: str) -> bool:
    secret = getattr(settings, "FLUTTERWAVE_SECRET_KEY", "")
    if not secret or not tx_ref:
        return False
    url = f"https://api.flutterwave.com/v3/transactions/verify_by_reference?tx_ref={tx_ref}"
    headers = {"Authorization": f"Bearer {secret}"}
    try:
        resp = requests.get(url, headers=headers, timeout=(
            getattr(settings, "FINANCE_HTTP_CONNECT_TIMEOUT", 6.0),
            getattr(settings, "FINANCE_HTTP_READ_TIMEOUT", 20.0),
        ))
        data = resp.json()
        return data.get("status") == "success" and data.get("data", {}).get("status") in {"successful", "success"}
    except Exception as e:
        logger.exception("Flutterwave verify failed for %s: %s", tx_ref, e)
        return False


# --------------------------- Stripe --------------------------
def stripe_create_checkout(invoice: Invoice, *, success_url: str, cancel_url: str) -> GatewayResult:
    try:
        import stripe
    except Exception:  # pragma: no cover
        return GatewayResult(ok=False, error="stripe_not_installed")

    secret = getattr(settings, "STRIPE_SECRET_KEY", "")
    if not secret:
        return GatewayResult(ok=False, error="stripe_not_configured")
    stripe.api_key = secret
    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": invoice.currency.lower(),
                        "product_data": {"name": f"Invoice {invoice.reference}"},
                        "unit_amount": int(Decimal(invoice.amount) * 100),
                    },
                    "quantity": 1,
                }
            ],
            success_url=success_url,
            cancel_url=cancel_url,
            client_reference_id=invoice.reference,
        )
        return GatewayResult(ok=True, provider_ref=session.id, error=session.url)
    except Exception as e:
        logger.exception("Stripe checkout create failed for %s: %s", invoice.reference, e)
        return GatewayResult(ok=False, error=str(e))


def stripe_construct_event(raw_body: bytes, sig_header: str):
    try:
        import stripe
    except Exception:  # pragma: no cover
        return None
    endpoint_secret = getattr(settings, "STRIPE_WEBHOOK_SECRET", "")
    if not endpoint_secret or not sig_header:
        return None
    try:
        return stripe.Webhook.construct_event(raw_body, sig_header, endpoint_secret)
    except Exception as e:
        logger.exception("Stripe construct event failed: %s", e)
        return None


def stripe_retrieve_session(session_id: str):
    try:
        import stripe
    except Exception:
        return None
    secret = getattr(settings, "STRIPE_SECRET_KEY", "")
    if not secret or not session_id:
        return None
    stripe.api_key = secret
    try:
        return stripe.checkout.Session.retrieve(session_id)
    except Exception as e:
        logger.exception("Stripe retrieve session failed for %s: %s", session_id, e)
        return None
