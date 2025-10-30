from __future__ import annotations

from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.utils.text import slugify
from django.urls import reverse, NoReverseMatch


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


class Term(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=24, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ["-starts_on", "name"]
        constraints = [
            UniqueConstraint(Lower("name"), name="uniq_term_name_ci"),
        ]
        indexes = [
            models.Index("starts_on", name="idx_term_starts_on"),
            models.Index("is_current", name="idx_term_is_current"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:courses")
        except NoReverseMatch:
            return reverse("core:home")

