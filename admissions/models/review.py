from __future__ import annotations

from django.conf import settings
from django.db import models

try:
    from .application import Application  # type: ignore
except Exception:
    Application = None  # type: ignore


class ApplicationReview(models.Model):
    if Application is not None:
        application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name="review")
    else:
        application = models.OneToOneField("admissions.Application", on_delete=models.CASCADE, related_name="+")  # type: ignore

    is_complete = models.BooleanField(default=False)
    has_required_docs = models.BooleanField(default=False)
    is_eligible = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"Review for {getattr(self.application, 'reference', '')}"

