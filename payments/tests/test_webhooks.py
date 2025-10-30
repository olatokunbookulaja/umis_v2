from __future__ import annotations

import hmac
import hashlib
import json

from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from payments.models import Invoice, Payment


class PaystackWebhookTest(TestCase):
    @override_settings(PAYSTACK_SECRET_KEY="testsecret")
    def test_paystack_webhook_marks_paid(self):
        User = get_user_model()
        user = User.objects.create_user(username="alice", password="pass", email="a@example.com")
        inv = Invoice.objects.create(user=user, reference="INV-123", amount=Decimal("100.00"), currency="NGN", status=Invoice.Status.ISSUED)
        pay = Payment.objects.create(invoice=inv, amount=inv.amount, currency=inv.currency, gateway=Payment.Gateway.PAYSTACK, status=Payment.Status.INITIATED, provider_ref=inv.reference)

        payload = {
            "event": "charge.success",
            "data": {"status": "success", "reference": inv.reference},
        }
        body = json.dumps(payload).encode("utf-8")
        sig = hmac.new(b"testsecret", body, hashlib.sha512).hexdigest()
        url = reverse("payments:paystack_webhook")
        resp = self.client.post(url, body, content_type="application/json", HTTP_X_PAYSTACK_SIGNATURE=sig)
        self.assertEqual(resp.status_code, 200)

        pay.refresh_from_db()
        inv.refresh_from_db()
        self.assertEqual(pay.status, Payment.Status.SUCCESS)
        self.assertEqual(inv.status, Invoice.Status.PAID)


class FlutterwaveWebhookTest(TestCase):
    @override_settings(FLW_WEBHOOK_SECRET="whsec")
    def test_flutterwave_webhook_marks_paid(self):
        User = get_user_model()
        user = User.objects.create_user(username="flw", password="pass", email="flw@example.com")
        inv = Invoice.objects.create(user=user, reference="INV-FLW", amount=Decimal("50.00"), currency="NGN", status=Invoice.Status.ISSUED)
        pay = Payment.objects.create(invoice=inv, amount=inv.amount, currency=inv.currency, gateway=Payment.Gateway.FLUTTERWAVE, status=Payment.Status.INITIATED, provider_ref=inv.reference)

        payload = {"data": {"status": "successful", "tx_ref": inv.reference}}
        body = json.dumps(payload)
        url = reverse("payments:flutterwave_webhook")
        resp = self.client.post(url, body, content_type="application/json", HTTP_VERIF_HASH="whsec")
        self.assertEqual(resp.status_code, 200)
        pay.refresh_from_db()
        inv.refresh_from_db()
        self.assertEqual(pay.status, Payment.Status.SUCCESS)
        self.assertEqual(inv.status, Invoice.Status.PAID)


class StripeWebhookTest(TestCase):
    def test_stripe_webhook_marks_paid(self):
        User = get_user_model()
        user = User.objects.create_user(username="stp", password="pass", email="stp@example.com")
        inv = Invoice.objects.create(user=user, reference="INV-STP", amount=Decimal("75.00"), currency="USD", status=Invoice.Status.ISSUED)
        pay = Payment.objects.create(invoice=inv, amount=inv.amount, currency=inv.currency, gateway=Payment.Gateway.STRIPE, status=Payment.Status.INITIATED, provider_ref="sess_123")

        event = {"type": "checkout.session.completed", "data": {"object": {"id": "sess_123"}}}
        url = reverse("payments:stripe_webhook")

        # Patch stripe_construct_event to return our fake event
        from unittest.mock import patch
        with patch("payments.services.gateways.stripe_construct_event", return_value=event):
            resp = self.client.post(url, "{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="dummy")
        self.assertEqual(resp.status_code, 200)
        pay.refresh_from_db()
        inv.refresh_from_db()
        self.assertEqual(pay.status, Payment.Status.SUCCESS)
        self.assertEqual(inv.status, Invoice.Status.PAID)
