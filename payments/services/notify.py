from __future__ import annotations

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from payments.models import Invoice
try:
    from payments.services.receipt_pdf import render_receipt
except Exception:
    render_receipt = None  # type: ignore
from documents.services.reporting import render_simple_pdf


def email_invoice_pdf(invoice: Invoice) -> bool:
    to_email = getattr(invoice.user, "email", "")
    if not to_email:
        return False

    ctx = {
        "invoice": invoice,
        "user": invoice.user,
        "verify_url": f"{getattr(settings, 'SITE_BASE_URL', '').rstrip('/')}/payments/verify/{invoice.reference}/",
    }

    subject = render_to_string("email/receipt_email_subject.txt", ctx).strip() or f"Payment receipt for {invoice.reference}"
    text_body = render_to_string("email/receipt_email.txt", ctx)
    html_body = None
    try:
        html_body = render_to_string("email/receipt_email.html", ctx)
    except Exception:
        html_body = None

    # Generate PDF (rich or simple fallback)
    if render_receipt is not None:
        pdf = render_receipt(invoice)
    else:
        pdf = render_simple_pdf(
            title=f"Receipt {invoice.reference}",
            content_lines=[
                f"Receipt for Invoice: {invoice.reference}",
                f"User ID: {invoice.user_id}",
                f"Amount: {invoice.currency} {invoice.amount}",
                f"Status: {invoice.status}",
            ],
        )

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
        to=[to_email],
    )
    if html_body:
        email.attach_alternative(html_body, "text/html")
    email.attach(filename=f"receipt-{invoice.reference}.pdf", content=pdf, mimetype="application/pdf")
    try:
        email.send(fail_silently=True)
        return True
    except Exception:
        return False
