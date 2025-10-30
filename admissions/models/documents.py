from __future__ import annotations

import os
from django.db import models
from django.utils.translation import gettext_lazy as _

try:
    from .application import Application  # type: ignore
except Exception:
    Application = None  # type: ignore


def _upload_path(instance: models.Model, filename: str) -> str:
    app = getattr(instance, "application", None)
    ref = getattr(app, "reference", "app")
    # preserve extension
    base, ext = os.path.splitext(filename)
    safe_base = base[:50].replace(" ", "_")
    return f"admissions/{ref}/{safe_base}{ext.lower()}"


class DocumentUpload(models.Model):
    class DocType(models.TextChoices):
        TRANSCRIPT = "TRANSCRIPT", _("Transcript")
        CERTIFICATE = "CERTIFICATE", _("Certificate")
        ID = "ID", _("Identity Document")
        PHOTO = "PHOTO", _("Passport Photo")
        OTHER = "OTHER", _("Other")

    if Application is not None:
        application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="documents")
    else:
        application = models.ForeignKey("admissions.Application", on_delete=models.CASCADE, related_name="+")  # type: ignore

    doc_type = models.CharField(max_length=16, choices=DocType.choices, default=DocType.OTHER)
    file = models.FileField(upload_to=_upload_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    notes = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.doc_type} — {getattr(self.application, 'reference', 'app')}"


class Referee(models.Model):
    if Application is not None:
        application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="referees")
    else:
        application = models.ForeignKey("admissions.Application", on_delete=models.CASCADE, related_name="+")  # type: ignore

    name = models.CharField(max_length=160)
    email = models.EmailField()
    relationship = models.CharField(max_length=120, blank=True)
    letter = models.FileField(upload_to=_upload_path, blank=True, null=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"Referee for {getattr(self.application, 'reference', 'app')} — {self.name}"

