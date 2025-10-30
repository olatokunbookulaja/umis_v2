# people/models/profile_alumni.py
from __future__ import annotations

from typing import Optional
from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse

try:
    from academics.models import Program  # type: ignore
except Exception:
    Program = None  # type: ignore


class AlumniProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="alumni_profile",
    )

    alumni_id = models.CharField(
        max_length=32,
        unique=True,
        validators=[RegexValidator(r"^[A-Z0-9\-\.\/]+$", "Only A–Z, 0–9 and -./ allowed.")],
        help_text="Alumni ID (unique).",
    )

    title = models.CharField(max_length=32, blank=True)
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    other_names = models.CharField(max_length=120, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    photo = models.ImageField(upload_to="people/alumni/photos/", blank=True, null=True)

    # Graduation metadata
    if Program is not None:
        program = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, related_name="alumni")
    else:
        program = models.ForeignKey("academics.Program", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    degree_awarded = models.CharField(max_length=120, blank=True, help_text="e.g., B.Sc. Computer Science")
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    transcript_request_count = models.PositiveIntegerField(default=0)

    current_employer = models.CharField(max_length=200, blank=True)
    current_role = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=160, blank=True)

    is_locked = models.BooleanField(default=False, help_text="Lock to prevent user edits.")
    extra = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-graduation_year", "last_name", "first_name", "pk"]
        indexes = [
            models.Index(fields=["alumni_id"]),
            models.Index(fields=["graduation_year"]),
            models.Index(fields=["last_name", "first_name"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user"], name="uniq_alumniprofile_user"),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} [{self.alumni_id}]"

    @property
    def full_name(self) -> str:
        parts = [self.title, self.first_name or self.user.first_name, self.other_names, self.last_name or self.user.last_name]
        return " ".join(p for p in parts if p).strip() or self.user.get_username()

    def get_absolute_url(self) -> str:
        return reverse("people:alumni_detail", kwargs={"pk": self.pk})

    def can_user_edit(self, acting_user) -> bool:
        return not self.is_locked and (acting_user.is_superuser or acting_user == self.user)

    # Simple helper you can call when a transcript is fulfilled
    def increment_transcript_requests(self, by: int = 1) -> None:
        self.transcript_request_count = (self.transcript_request_count or 0) + max(1, by)
        self.save(update_fields=["transcript_request_count", "updated_at"])
