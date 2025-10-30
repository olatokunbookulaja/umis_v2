from __future__ import annotations

from django.db import models

try:
    from .grant import Grant  # type: ignore
except Exception:
    Grant = None  # type: ignore


class Project(models.Model):
    title = models.CharField(max_length=200)
    if Grant is not None:
        grant = models.ForeignKey(Grant, on_delete=models.SET_NULL, null=True, blank=True, related_name="projects")
    else:
        grant = models.ForeignKey("research.Grant", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    status = models.CharField(max_length=32, default="ONGOING")
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        from django.urls import reverse
        return reverse("research:project_detail", kwargs={"pk": self.pk})
