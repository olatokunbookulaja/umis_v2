from __future__ import annotations

from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import NoReverseMatch, reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

# Link to org structure optionally
try:
    from core.models.org_structure import Department  # type: ignore
except Exception:
    Department = None  # type: ignore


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


class Program(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=24, blank=True)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    if Department is not None:
        department = models.ForeignKey(
            Department, on_delete=models.PROTECT, related_name="programs", null=True, blank=True
        )
    else:
        department = models.ForeignKey(
            "core.Department", on_delete=models.PROTECT, related_name="+", null=True, blank=True
        )  # type: ignore

    class Meta:
        ordering = ["name"]
        constraints = [
            UniqueConstraint(Lower("name"), name="uniq_program_name_ci"),
        ]
        indexes = [
            models.Index(Lower("name"), name="idx_program_name_ci"),
            models.Index("code", name="idx_program_code"),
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
            return reverse("core:programme_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")

