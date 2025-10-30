# core/models/geography.py
from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import NoReverseMatch, reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


def _unique_slugify(
    instance, value: str, max_len: int = 200, field: str = "slug"
) -> str:
    base = slugify(value)[:max_len] or "item"
    slug = base
    Model = instance.__class__
    i = 2
    while Model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        suffix = f"-{i}"
        slug = base[: (max_len - len(suffix))] + suffix
        i += 1
    return slug


class State(models.Model):
    name = models.CharField(max_length=150)
    code = models.CharField(
        max_length=10, blank=True, help_text=_("Short code (e.g., 'LA' for Lagos).")
    )
    slug = models.SlugField(max_length=200, unique=True)
    country = models.CharField(max_length=100, default="Nigeria")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            UniqueConstraint(Lower("name"), name="uniq_state_name_ci"),
        ]
        indexes = [
            models.Index(Lower("name"), name="idx_state_name_ci"),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.country})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:state_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")


class County(models.Model):
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name="counties")
    name = models.CharField(
        max_length=150, verbose_name=_("Local Government Area Name")
    )
    slug = models.SlugField(
        max_length=200, verbose_name=_("Local Government Area Slug")
    )
    code = models.CharField(
        max_length=16, blank=True, verbose_name=_("Local Government Area Postal Code")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))

    class Meta:
        ordering = ["state__name", "name"]
        verbose_name = _("Local Government Area")
        verbose_name_plural = _("Local Government Areas")
        constraints = [
            UniqueConstraint(
                "state", Lower("name"), name="uniq_county_name_per_state_ci"
            ),
            UniqueConstraint("state", "slug", name="uniq_county_slug_per_state"),
        ]
        indexes = [
            models.Index("state", Lower("name"), name="idx_county_state_name_ci"),
        ]

    def __str__(self) -> str:
        return f"{self.name}, {self.state.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse(
                "core:county_detail",
                kwargs={"state_slug": self.state.slug, "slug": self.slug},
            )
        except NoReverseMatch:
            return reverse("core:home")


class City(models.Model):
    county = models.ForeignKey(County, on_delete=models.CASCADE, related_name="cities")
    state = models.ForeignKey(State, on_delete=models.PROTECT, related_name="cities")
    name = models.CharField(max_length=150, verbose_name=_("City/Town Name"))
    slug = models.SlugField(max_length=200, verbose_name=_("City/Town Slug"))
    latitude = models.DecimalField(
        max_digits=8,
        decimal_places=5,
        null=True,
        blank=True,
        verbose_name=_("Latitude"),
    )
    longitude = models.DecimalField(
        max_digits=8,
        decimal_places=5,
        null=True,
        blank=True,
        verbose_name=_("Longitude"),
    )
    elevation_m = models.IntegerField(
        null=True, blank=True, verbose_name=_("Elevation (m)")
    )
    population = models.PositiveIntegerField(
        null=True, blank=True, verbose_name=_("Population")
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["state__name", "county__name", "name"]
        verbose_name = _("City/Town")
        verbose_name_plural = _("Cities/Towns")
        constraints = [
            UniqueConstraint(
                "county", Lower("name"), name="uniq_city_name_per_county_ci"
            ),
            UniqueConstraint("county", "slug", name="uniq_city_slug_per_county"),
        ]
        indexes = [
            models.Index("county", Lower("name"), name="idx_city_county_name_ci"),
        ]

    def __str__(self) -> str:
        return f"{self.name}, {self.county.name}"

    def clean(self):
        # Ensure chain consistency: city.state == county.state
        if self.county and self.state and self.county.state.pk != self.state.pk:
            raise ValidationError(
                {"state": _("City state must match the county's state.")}
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        self.full_clean()
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse(
                "core:city_detail",
                kwargs={
                    "state_slug": self.state.slug,
                    "county_slug": self.county.slug,
                    "slug": self.slug,
                },
            )
        except NoReverseMatch:
            return reverse("core:home")


class Campus(models.Model):
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name="campuses")
    name = models.CharField(max_length=200, verbose_name=_("Campus Name"))
    slug = models.SlugField(max_length=200, verbose_name=_("Campus Slug"))
    code = models.CharField(
        max_length=24,
        blank=True,
        help_text=_("Short code (e.g., MAIN, MED, SAT)."),
        verbose_name=_("Campus Code"),
    )
    address = models.CharField(
        max_length=255, blank=True, verbose_name=_("Campus Address")
    )
    is_main_campus = models.BooleanField(
        default=False, verbose_name=_("Is Main Campus")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))

    class Meta:
        ordering = ["city__name", "name"]
        verbose_name = _("Campus")
        verbose_name_plural = _("Campuses")
        constraints = [
            UniqueConstraint(
                "city", Lower("name"), name="uniq_campus_name_per_city_ci"
            ),
            UniqueConstraint("city", "slug", name="uniq_campus_slug_per_city"),
        ]
        indexes = [
            models.Index("city", Lower("name"), name="idx_campus_city_name_ci"),
        ]

    def __str__(self) -> str:
        return f"{self.name} Campus"

    @property
    def county(self) -> County:
        return self.city.county

    @property
    def state(self) -> State:
        return self.city.state

    def clean(self):
        # No extra cross-check needed: City already enforces chain with County/State.
        pass

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        self.full_clean()
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse(
                "core:campus_detail",
                kwargs={
                    "state_slug": self.state.slug,
                    "county_slug": self.county.slug,
                    "city_slug": self.city.slug,
                    "slug": self.slug,
                },
            )
        except NoReverseMatch:
            return reverse("core:home")
