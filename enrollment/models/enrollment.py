from __future__ import annotations

from django.db import models

try:
    from people.models.profile_student import StudentProfile  # type: ignore
except Exception:
    StudentProfile = None  # type: ignore

try:
    from academics.models.section import Section  # type: ignore
except Exception:
    Section = None  # type: ignore


class Enrollment(models.Model):
    if StudentProfile is not None:
        student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="enrollments")
    else:
        student = models.ForeignKey("people.StudentProfile", on_delete=models.CASCADE, related_name="+")  # type: ignore

    if Section is not None:
        section = models.ForeignKey(Section, on_delete=models.PROTECT, related_name="enrollments")
    else:
        section = models.ForeignKey("academics.Section", on_delete=models.PROTECT, related_name="+")  # type: ignore

    added_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-added_at"]
        unique_together = ("student", "section")

    def __str__(self) -> str:  # pragma: no cover
        return f"{getattr(self.student, 'full_name', 'Student')} → {getattr(self.section, 'code', 'Section')}"

