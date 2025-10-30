from __future__ import annotations

from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import reverse, NoReverseMatch
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


def _unique_slugify(instance, value: str, max_len: int = 200, field: str = "slug") -> str:
    base = slugify(value)[:max_len] or "item"
    slug = base
    Model = instance.__class__
    i = 2
    while Model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        suffix = f"-{i}"
        slug = base[: (max_len - len(suffix))] + suffix
        i += 1
    return slug


class AdmissionCycle(models.Model):
    class Status(models.TextChoices):
        OPEN = "OPEN", _("Open")
        CLOSED = "CLOSED", _("Closed")

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    opens_on = models.DateField(null=True, blank=True)
    closes_on = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-opens_on", "title"]
        constraints = [
            UniqueConstraint(Lower("title"), name="uniq_admcycle_title_ci"),
        ]
        indexes = [
            models.Index(Lower("title"), name="idx_admcycle_title_ci"),
            models.Index("status", name="idx_admcycle_status"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.title)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("admissions:cycle_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")

