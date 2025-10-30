from __future__ import annotations

from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import NoReverseMatch, reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

try:
    from .program import Program  # type: ignore
except Exception:
    Program = None  # type: ignore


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


class Course(models.Model):
    title = models.CharField(max_length=200)
    code = models.CharField(max_length=24)
    slug = models.SlugField(max_length=200)
    units = models.DecimalField(max_digits=4, decimal_places=1, default=3.0)
    outline = models.TextField(blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    if Program is not None:
        program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name="courses", null=True, blank=True)
    else:
        program = models.ForeignKey("academics.Program", on_delete=models.PROTECT, related_name="+", null=True, blank=True)  # type: ignore

    class Meta:
        ordering = ["code", "title"]
        constraints = [
            UniqueConstraint(Lower("code"), name="uniq_course_code_ci"),
        ]
        indexes = [
            models.Index(Lower("title"), name="idx_course_title_ci"),
            models.Index("code", name="idx_course_code"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code} — {self.title}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, f"{self.code}-{self.title}")
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, f"{self.code}-{self.title}")
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:courses")
        except NoReverseMatch:
            return reverse("core:home")

