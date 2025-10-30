# people/models/profile_staff.py

from __future__ import annotations

from typing import Optional
from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

# Be resilient if org models aren’t ready yet
try:
    from core.org_structure import Department, Faculty, Office  # type: ignore
except Exception:
    Department = Faculty = Office = None  # type: ignore


class StaffProfile(models.Model):
    class EmploymentStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        LEAVE = "LEAVE", "On Leave"
        SABBATICAL = "SABBATICAL", "Sabbatical"
        RETIRED = "RETIRED", "Retired"
        TERMINATED = "TERMINATED", "Terminated"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )

    staff_number = models.CharField(
        max_length=32,
        unique=True,
        help_text="Institution staff number (unique).",
        validators=[RegexValidator(r"^[A-Z0-9\-\.\/]+$", "Only A–Z, 0–9 and -./ allowed.")],
    )

    title = models.CharField(max_length=32, blank=True, help_text="Mr, Ms, Dr, Prof…")
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    other_names = models.CharField(max_length=120, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    photo = models.ImageField(upload_to="people/staff/photos/", blank=True, null=True)

    # Org placement (optional FKs; stay resilient if those apps aren’t loaded)
    if Department is not None:
        department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="staff")
    else:
        department = models.ForeignKey("core.Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    if Faculty is not None:
        faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name="staff")
    else:
        faculty = models.ForeignKey("core.Faculty", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    if Office is not None:
        office = models.ForeignKey(Office, on_delete=models.SET_NULL, null=True, blank=True, related_name="staff")
    else:
        office = models.ForeignKey("core.Office", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    position = models.CharField(max_length=120, blank=True, help_text="e.g., Senior Lecturer, Registrar")
    employment_status = models.CharField(max_length=12, choices=EmploymentStatus.choices, default=EmploymentStatus.ACTIVE)

    date_hired = models.DateField(null=True, blank=True)
    date_left = models.DateField(null=True, blank=True)

    is_locked = models.BooleanField(default=False, help_text="Lock to prevent user edits.")
    extra = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        indexes = [
            models.Index(fields=["staff_number"]),
            models.Index(fields=["employment_status"]),
            models.Index(fields=["last_name", "first_name"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user"], name="uniq_staffprofile_user"),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} [{self.staff_number}]"

    @property
    def full_name(self) -> str:
        parts = [self.title, self.first_name or self.user.first_name, self.other_names, self.last_name or self.user.last_name]
        return " ".join(p for p in parts if p).strip() or self.user.get_username()

    def get_absolute_url(self) -> str:
        return reverse("people:staff_detail", kwargs={"pk": self.pk})

    # Soft guard helpers
    def can_user_edit(self, acting_user) -> bool:
        return not self.is_locked and (acting_user.is_superuser or acting_user == self.user)

    # Convenience hooks
    def mark_inactive(self, when: Optional[timezone.datetime] = None) -> None:
        self.employment_status = self.EmploymentStatus.TERMINATED
        if when and not self.date_left:
            self.date_left = when.date()
        self.save(update_fields=["employment_status", "date_left", "updated_at"])
