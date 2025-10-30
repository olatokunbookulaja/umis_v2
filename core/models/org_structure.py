# core/models/org_structure.py

from __future__ import annotations

from core.models.institution import Institution
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import reverse, NoReverseMatch
from django.utils.text import slugify

def _unique_slugify(instance, value: str, max_len: int = 200, field: str = "slug") -> str:
    base = slugify(value)[:max_len] or "item"
    slug = base
    Model = instance.__class__
    i = 2
    while Model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        suffix = f"-{i}"
        slug = (base[: (max_len - len(suffix))] + suffix)
        i += 1
    return slug

class Faculty(models.Model):
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name="faculties")
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=24, blank=True)
    slug = models.SlugField(max_length=200)
    is_active = models.BooleanField(default=True)
    dean = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="faculties_as_dean",
    )

    class Meta:
        ordering = ["institution__name", "name"]
        constraints = [
            UniqueConstraint("institution", Lower("name"), name="uniq_faculty_name_per_inst_ci"),
            UniqueConstraint("institution", "slug", name="uniq_faculty_slug_per_inst"),
        ]
        indexes = [
            models.Index("institution", Lower("name"), name="idx_faculty_inst_name_ci"),
        ]

    def __str__(self) -> str:
        return f"{self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:faculty_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")

class Department(models.Model):
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name="departments")
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children")
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=24, blank=True)
    slug = models.SlugField(max_length=200)
    is_active = models.BooleanField(default=True)
    head = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,      
        blank=True,
        related_name="departments_as_head",
    )
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    additional_info = models.TextField(blank=True)

    class Meta:
        ordering = ["faculty__name", "name"]
        constraints = [
            UniqueConstraint("faculty", Lower("name"), name="uniq_dept_name_per_fac_ci"),
            UniqueConstraint("faculty", "slug", name="uniq_dept_slug_per_fac"),
        ]
        indexes = [
            models.Index("faculty", Lower("name"), name="idx_dept_fac_name_ci"),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:department_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")

class Office(models.Model):
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name="offices")
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children")
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200)
    is_active = models.BooleanField(default=True)
    head = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="offices_as_head",
    )   

    class Meta:
        ordering = ["institution__name", "name"]
        constraints = [
            UniqueConstraint("institution", Lower("name"), name="uniq_office_name_per_inst_ci"),
            UniqueConstraint("institution", "slug", name="uniq_office_slug_per_inst"),
        ]
        indexes = [
            models.Index("institution", Lower("name"), name="idx_office_inst_name_ci"),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:office_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")

class Committee(models.Model):
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name="committees")
    parent = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="subcommittees")
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200)
    is_active = models.BooleanField(default=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    head = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="committees_as_head",
    )   

    class Meta:
        ordering = ["institution__name", "name"]
        constraints = [
            UniqueConstraint("institution", Lower("name"), name="uniq_committee_name_per_inst_ci"),
            UniqueConstraint("institution", "slug", name="uniq_committee_slug_per_inst"),
        ]
        indexes = [
            models.Index("institution", Lower("name"), name="idx_committee_inst_name_ci"),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _unique_slugify(self, self.name)
        else:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        try:
            return reverse("core:committee_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:home")
