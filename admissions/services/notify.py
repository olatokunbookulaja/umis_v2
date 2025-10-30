from __future__ import annotations

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse

from admissions.models import Application


def email_offer_notice(app: Application) -> bool:
    user = app.user
    if not getattr(user, "email", None):
        return False
    base = getattr(settings, "SITE_BASE_URL", "")
    detail_path = reverse("admissions:application_detail", kwargs={"reference": app.reference})
    ctx = {
        "user": user,
        "application": app,
        "detail_url": f"{base.rstrip('/')}{detail_path}",
        "brand_name": getattr(settings, "UNIVERSITY_NAME", "University"),
    }

    subject = render_to_string("email/offer_subject.txt", ctx).strip() or f"Offer of Admission — {app.reference}"
    text_body = render_to_string("email/offer.txt", ctx)
    try:
        html_body = render_to_string("email/offer.html", ctx)
    except Exception:
        html_body = None

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
        to=[user.email],
    )
    if html_body:
        email.attach_alternative(html_body, "text/html")
    try:
        email.send(fail_silently=True)
        return True
    except Exception:
        return False
