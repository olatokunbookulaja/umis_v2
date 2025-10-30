from __future__ import annotations

from django.conf import settings
from django.db import models
from django.urls import reverse

try:
    from academics.models import Course  # type: ignore
except Exception:
    Course = None  # type: ignore


class Assignment(models.Model):
    if Course is not None:
        course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assignments")
    else:
        course = models.ForeignKey("academics.Course", on_delete=models.CASCADE, related_name="+")  # type: ignore

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.course}: {self.title}"

    def get_absolute_url(self) -> str:
        return reverse("lms:assignment_detail", kwargs={"pk": self.pk})


class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="submissions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions")
    submitted_at = models.DateTimeField(auto_now_add=True)
    score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    content = models.TextField(blank=True)

    class Meta:
        unique_together = ("assignment", "user")

    def __str__(self) -> str:
        return f"{self.user_id} → {self.assignment_id}"

