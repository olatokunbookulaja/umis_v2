from __future__ import annotations

from django.db import models


class Asset(models.Model):
    name = models.CharField(max_length=120)
    serial = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=160, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name

