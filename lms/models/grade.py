from __future__ import annotations

from django.db import models

try:
    from .assignment import Assignment  # type: ignore
except Exception:
    Assignment = None  # type: ignore


class GradeItem(models.Model):
    if Assignment is not None:
        assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="grades")
    else:
        assignment = models.ForeignKey("lms.Assignment", on_delete=models.CASCADE, related_name="+")  # type: ignore
    max_score = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=100)

    def __str__(self) -> str:  # pragma: no cover
        return f"GradeItem for {self.assignment_id}"

