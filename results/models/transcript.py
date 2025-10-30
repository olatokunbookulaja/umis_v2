from __future__ import annotations

from django.db import models

try:
    from people.models.profile_student import StudentProfile  # type: ignore
except Exception:
    StudentProfile = None  # type: ignore


class Transcript(models.Model):
    if StudentProfile is not None:
        student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="transcripts")
    else:
        student = models.ForeignKey("people.StudentProfile", on_delete=models.CASCADE, related_name="+")  # type: ignore
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"Transcript {self.pk} for {self.student_id}"

