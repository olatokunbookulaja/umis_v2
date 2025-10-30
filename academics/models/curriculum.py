from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _

try:
    from .program import Program  # type: ignore
except Exception:
    Program = None  # type: ignore


class Curriculum(models.Model):
    if Program is not None:
        program = models.OneToOneField(Program, on_delete=models.CASCADE, related_name="curriculum")
    else:
        program = models.OneToOneField("academics.Program", on_delete=models.CASCADE, related_name="+")  # type: ignore

    version = models.CharField(max_length=32, default="2025")
    effective_from = models.DateField(null=True, blank=True)
    effective_to = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = _("Curriculum")
        verbose_name_plural = _("Curricula")

    def __str__(self) -> str:  # pragma: no cover
        return f"{getattr(self.program, 'name', 'Program')} ({self.version})"

