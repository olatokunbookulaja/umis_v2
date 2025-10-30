
# people/models/profile_student.py
from __future__ import annotations

from typing import Optional
from django.conf import settings
from django.core.validators import RegexValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

try:
    from academics.models import Program  # type: ignore
except Exception:
    Program = None  # type: ignore

try:
    from core.models.org_structure import Department, Faculty  # type: ignore
except Exception:
    Department = Faculty = None  # type: ignore


class StudentProfile(models.Model):
    class StudyStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"
        GRADUATED = "GRADUATED", "Graduated"
        DEFERRED = "DEFERRED", "Deferred"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )

    matric_number = models.CharField(
        max_length=32,
        unique=True,
        validators=[RegexValidator(r"^[A-Z0-9\-\.\/]+$", "Only A–Z, 0–9 and -./ allowed.")],
        help_text="Matric/Registration number (unique).",
    )

    title = models.CharField(max_length=32, blank=True)
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    other_names = models.CharField(max_length=120, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    dob = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="people/students/photos/", blank=True, null=True)

    # Academic placement
    if Program is not None:
        program = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    else:
        program = models.ForeignKey("academics.Program", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    if Department is not None:
        department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    else:
        department = models.ForeignKey("core.Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    if Faculty is not None:
        faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    else:
        faculty = models.ForeignKey("core.Faculty", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    level = models.PositiveIntegerField(default=100, validators=[MinValueValidator(1)], help_text="e.g., 100, 200, 300…")
    entry_session = models.CharField(max_length=16, blank=True, help_text="e.g., 2025/2026")
    graduation_session = models.CharField(max_length=16, blank=True)

    status = models.CharField(max_length=12, choices=StudyStatus.choices, default=StudyStatus.ACTIVE)

    is_locked = models.BooleanField(default=False, help_text="Lock to prevent user edits.")
    extra = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        indexes = [
            models.Index(fields=["matric_number"]),
            models.Index(fields=["status"]),
            models.Index(fields=["last_name", "first_name"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user"], name="uniq_studentprofile_user"),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} [{self.matric_number}]"

    @property
    def full_name(self) -> str:
        parts = [self.title, self.first_name or self.user.first_name, self.other_names, self.last_name or self.user.last_name]
        return " ".join(p for p in parts if p).strip() or self.user.get_username()

    def get_absolute_url(self) -> str:
        return reverse("people:student_detail", kwargs={"pk": self.pk})

    def can_user_edit(self, acting_user) -> bool:
        return not self.is_locked and (acting_user.is_superuser or acting_user == self.user)

    # Convenience hooks often used by your workflows
    def mark_graduated(self, session: Optional[str] = None) -> None:
        self.status = self.StudyStatus.GRADUATED
        if session:
            self.graduation_session = session
        self.save(update_fields=["status", "graduation_session", "updated_at"])
