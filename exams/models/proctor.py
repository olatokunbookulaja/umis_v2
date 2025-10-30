from __future__ import annotations

from django.conf import settings
from django.db import models

try:
    from .exam import Exam  # type: ignore
except Exception:
    Exam = None  # type: ignore


class ProctorSession(models.Model):
    if Exam is not None:
        exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="proctor_sessions")
    else:
        exam = models.ForeignKey("exams.Exam", on_delete=models.CASCADE, related_name="+")  # type: ignore
    proctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"Proctor for {self.exam_id}"

