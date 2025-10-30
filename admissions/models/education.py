from __future__ import annotations

from django.db import models

try:
    from .application import Application  # type: ignore
except Exception:
    Application = None  # type: ignore


class EducationHistory(models.Model):
    if Application is not None:
        application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="education")
    else:
        application = models.ForeignKey("admissions.Application", on_delete=models.CASCADE, related_name="+")  # type: ignore

    institution_name = models.CharField(max_length=200)
    qualification = models.CharField(max_length=120, blank=True)
    field_of_study = models.CharField(max_length=120, blank=True)
    start_year = models.PositiveIntegerField(null=True, blank=True)
    end_year = models.PositiveIntegerField(null=True, blank=True)
    grade = models.CharField(max_length=64, blank=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.institution_name} — {self.qualification}"

