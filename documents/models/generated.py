from __future__ import annotations

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

try:
    from .template import DocumentTemplate  # type: ignore
except Exception:
    DocumentTemplate = None  # type: ignore


class GeneratedDocument(models.Model):
    if DocumentTemplate is not None:
        template = models.ForeignKey(DocumentTemplate, on_delete=models.SET_NULL, null=True, related_name="generated")
    else:
        template = models.ForeignKey("documents.DocumentTemplate", on_delete=models.SET_NULL, null=True, related_name="+")  # type: ignore

    # Generic relation to the source object this document was generated from
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")

    file = models.FileField(upload_to="documents/generated/")
    created_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at", "pk"]
        indexes = [
            models.Index(fields=["content_type", "object_id"], name="idx_doc_ct_obj"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"Document #{self.pk}"

