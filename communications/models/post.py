from __future__ import annotations

from django.db import models
from django.db.models.functions import Lower
from django.db.models import UniqueConstraint
from django.urls import reverse, NoReverseMatch
from django.utils.text import slugify


def _unique_slugify(instance, value: str, max_len: int = 200, field: str = "slug") -> str:
    base = slugify(value)[:max_len] or "post"
    slug = base
    Model = instance.__class__
    i = 2
    while Model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        suffix = f"-{i}"
        slug = base[: (max_len - len(suffix))] + suffix
        i += 1
    return slug


class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    body = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    published_at = models.DateTimeField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    featured_priority = models.PositiveSmallIntegerField(default=0, help_text="Higher shows first among featured")

    class Meta:
        ordering = ["-is_featured", "-featured_priority", "-published_at", "title"]
        constraints = [
            UniqueConstraint(Lower("title"), name="uniq_post_title_ci"),
        ]
        indexes = [
            models.Index("is_published", name="idx_post_published"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("communications:post_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:news")
