from __future__ import annotations

from django.db import models


class Publication(models.Model):
    title = models.CharField(max_length=255)
    doi = models.CharField(max_length=120, blank=True)
    published_on = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        from django.urls import reverse
        return reverse("research:publication_detail", kwargs={"pk": self.pk})
