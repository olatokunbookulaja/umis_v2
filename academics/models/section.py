from __future__ import annotations

from django.db import models
from django.urls import reverse, NoReverseMatch

try:
    from .course import Course  # type: ignore
    from .term import Term  # type: ignore
except Exception:
    Course = Term = None  # type: ignore


class Section(models.Model):
    if Course is not None:
        course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="sections")
    else:
        course = models.ForeignKey("academics.Course", on_delete=models.CASCADE, related_name="+")  # type: ignore
    if Term is not None:
        term = models.ForeignKey(Term, on_delete=models.PROTECT, related_name="sections")
    else:
        term = models.ForeignKey("academics.Term", on_delete=models.PROTECT, related_name="+")  # type: ignore

    code = models.CharField(max_length=24, help_text="e.g., LEC001")
    capacity = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-term__starts_on", "course__code", "code"]
        indexes = [
            models.Index("term", name="idx_section_term"),
            models.Index("course", name="idx_section_course"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{getattr(self.course, 'code', 'COURSE')} {self.code}"

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:courses")
        except NoReverseMatch:
            return reverse("core:home")

