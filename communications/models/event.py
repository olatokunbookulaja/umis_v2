from __future__ import annotations

from django.db import models
from django.urls import reverse, NoReverseMatch
from django.utils.text import slugify


class Event(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    featured_priority = models.PositiveSmallIntegerField(default=0, help_text="Higher shows first among featured")

    class Meta:
        ordering = ["-is_featured", "-featured_priority", "-starts_at", "title"]
        indexes = [
            models.Index("starts_at", name="idx_event_starts_at"),
            models.Index("is_published", name="idx_event_published"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "event"
            slug = base
            Model = self.__class__
            i = 2
            while Model.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                suffix = f"-{i}"
                slug = base[: (200 - len(suffix))] + suffix
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("communications:event_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:events")
