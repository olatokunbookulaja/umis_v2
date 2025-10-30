from __future__ import annotations

from django.db import models

try:
    from people.models.profile_student import StudentProfile  # type: ignore
except Exception:
    StudentProfile = None  # type: ignore

try:
    from academics.models import Course, Term  # type: ignore
except Exception:
    Course = Term = None  # type: ignore


class Result(models.Model):
    if StudentProfile is not None:
        student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="results")
    else:
        student = models.ForeignKey("people.StudentProfile", on_delete=models.CASCADE, related_name="+")  # type: ignore
    if Course is not None:
        course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="results")
    else:
        course = models.ForeignKey("academics.Course", on_delete=models.CASCADE, related_name="+")  # type: ignore
    if Term is not None:
        term = models.ForeignKey(Term, on_delete=models.PROTECT, related_name="results")
    else:
        term = models.ForeignKey("academics.Term", on_delete=models.PROTECT, related_name="+")  # type: ignore

    score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    grade = models.CharField(max_length=4, blank=True)

    class Meta:
        unique_together = ("student", "course", "term")

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.student_id}-{self.course_id}-{self.term_id}"

