from __future__ import annotations

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

from payments.models import Invoice


def email_unpaid_reminder(invoice: Invoice) -> bool:
    to_email = getattr(invoice.user, "email", "")
    if not to_email:
        return False
    base = getattr(settings, "SITE_BASE_URL", "")
    ctx = {
        "invoice": invoice,
        "user": invoice.user,
        "pay_url": f"{base.rstrip('/')}/payments/initiate/test/?reference={invoice.reference}",
        "brand_name": getattr(settings, "UNIVERSITY_NAME", "University"),
    }
    subject = render_to_string("email/unpaid_reminder_subject.txt", ctx).strip() or f"Payment reminder for {invoice.reference}"
    text_body = render_to_string("email/unpaid_reminder.txt", ctx)
    try:
        html_body = render_to_string("email/unpaid_reminder.html", ctx)
    except Exception:
        html_body = None
    email = EmailMultiAlternatives(subject=subject, body=text_body, from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None), to=[to_email])
    if html_body:
        email.attach_alternative(html_body, "text/html")
    try:
        email.send(fail_silently=True)
        return True
    except Exception:
        return False
