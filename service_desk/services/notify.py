from __future__ import annotations

from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.urls import reverse

from service_desk.models import Request, RequestComment


def _send(to_email: str, subject: str, body: str) -> bool:
    if not to_email:
        return False
    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
        to=[to_email],
    )
    try:
        email.send(fail_silently=True)
        return True
    except Exception:
        return False


def notify_request_status(req: Request) -> None:
    base = getattr(settings, "SITE_BASE_URL", "")
    url = base.rstrip('/') + reverse("service_desk:request_detail", kwargs={"pk": req.pk})
    subject = f"Request status updated: {req.subject}"
    ctx = {
        "site_name": getattr(settings, "SITE_NAME", "UMIS"),
        "request": req,
        "url": url,
    }
    body_txt = render_to_string("service_desk/emails/request_status.txt", ctx)
    body_html = render_to_string("service_desk/emails/request_status.html", ctx)
    # Notify owner
    _send(getattr(req.user, "email", ""), subject, body_txt)
    # Optionally use HTML in a secondary channel or extend _send to handle alternatives
    # Notify assignee if present
    if getattr(req, "assigned_to", None):
        _send(getattr(req.assigned_to, "email", ""), subject, body_txt)


def notify_request_comment(comment: RequestComment) -> None:
    req = comment.request
    base = getattr(settings, "SITE_BASE_URL", "")
    url = base.rstrip('/') + reverse("service_desk:request_detail", kwargs={"pk": req.pk})
    subject = f"New comment on request: {req.subject}"
    ctx = {
        "site_name": getattr(settings, "SITE_NAME", "UMIS"),
        "request": req,
        "comment": comment,
        "url": url,
    }
    body_txt = render_to_string("service_desk/emails/request_comment.txt", ctx)
    body_html = render_to_string("service_desk/emails/request_comment.html", ctx)
    recipients = set()
    owner_email = getattr(req.user, "email", "")
    assignee_email = getattr(req.assigned_to, "email", "") if getattr(req, "assigned_to", None) else ""
    if owner_email and owner_email != getattr(comment.user, "email", ""):
        recipients.add(owner_email)
    if assignee_email and assignee_email != getattr(comment.user, "email", ""):
        recipients.add(assignee_email)
    for rcpt in recipients:
        _send(rcpt, subject, body_txt)
