from __future__ import annotations

from django.urls import path

from payments.views.public import initiate_payment, initiate_test_page
from payments.views.webhooks import paystack_webhook, flutterwave_webhook, stripe_webhook
from payments.views.pdf import invoice_pdf
from payments.views.return import paystack_return, flutterwave_return, stripe_return
from payments.views.verify import verify_receipt


app_name = "payments"

urlpatterns = [
    path("initiate/", initiate_payment, name="initiate"),
    path("initiate/test/", initiate_test_page, name="initiate_test"),
    path("webhook/paystack/", paystack_webhook, name="paystack_webhook"),
    path("webhook/flutterwave/", flutterwave_webhook, name="flutterwave_webhook"),
    path("webhook/stripe/", stripe_webhook, name="stripe_webhook"),
    path("invoices/<str:reference>/pdf/", invoice_pdf, name="invoice_pdf"),
    path("verify/<str:reference>/", verify_receipt, name="verify_receipt"),
    path("return/paystack/", paystack_return, name="paystack_return"),
    path("return/flutterwave/", flutterwave_return, name="flutterwave_return"),
    path("return/stripe/", stripe_return, name="stripe_return"),
]
