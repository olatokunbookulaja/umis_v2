from __future__ import annotations

from django.db import models


class Metric(models.Model):
    name = models.CharField(max_length=100)
    value = models.FloatField(default=0)
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.name}: {self.value}"

