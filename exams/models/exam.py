from __future__ import annotations

from django.db import models

try:
    from academics.models import Course, Term  # type: ignore
except Exception:
    Course = Term = None  # type: ignore


class Exam(models.Model):
    if Course is not None:
        course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="exams")
    else:
        course = models.ForeignKey("academics.Course", on_delete=models.CASCADE, related_name="+")  # type: ignore
    if Term is not None:
        term = models.ForeignKey(Term, on_delete=models.PROTECT, related_name="exams")
    else:
        term = models.ForeignKey("academics.Term", on_delete=models.PROTECT, related_name="+")  # type: ignore

    title = models.CharField(max_length=200)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=160, blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.title} — {getattr(self.course, 'code', '')}"

    def get_absolute_url(self) -> str:
        from django.urls import reverse
        return reverse("exams:exam_detail", kwargs={"pk": self.pk})
