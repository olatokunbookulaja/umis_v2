# people/models/profile_prospective.py
from __future__ import annotations

import hashlib
import re
from typing import Optional
from django.conf import settings
from django.core.validators import RegexValidator, MinValueValidator
from django.db import models, transaction
from django.urls import reverse
from django.utils import timezone

try:
    from academics.models import Program  # type: ignore
except Exception:
    Program = None  # type: ignore

# Optional: geo references if available
try:
    from core.models.geography import Country, State, County, City  # type: ignore
except Exception:
    Country = State = County = City = None  # type: ignore


NAME_LETTERS_RE = re.compile(r"[A-Za-z]+")


def _letters_only(text: str, max_len: int = 4) -> str:
    txt = "".join(NAME_LETTERS_RE.findall(text or "")).upper()
    return txt[:max_len]


def _make_applicant_id(*, dob, full_name: str, created_at) -> str:
    """Deterministic-but-unique ID:
    YYMMDD + initials (up to 4) + short hash of (created_at microseconds)
    Example:  990305-JDOE-7F3  (March 05, 1999, 'John Doe')
    """
    ymd = (dob.strftime("%y%m%d") if dob else timezone.now().strftime("%y%m%d"))
    initials = _letters_only(full_name, 4) or "APPL"
    # fold created_at to short hash for uniqueness while stable per record
    base = f"{ymd}-{initials}-{int(created_at.timestamp()*1_000_000):x}"
    # shorten: take last 3 hex chars as suffix
    suffix = hashlib.sha1(base.encode("utf-8")).hexdigest()[-3:].upper()
    return f"{ymd}-{initials}-{suffix}"


class ProspectiveProfile(models.Model):
    """Applicant profile / portal identity.
    Handles up to 3 programme choices and supports locking + promotion to Student.
    """

    class PortalStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUBMITTED = "SUBMITTED", "Application Submitted"
        OFFERED = "OFFERED", "Offer Issued"
        ACCEPTED = "ACCEPTED", "Offer Accepted"
        REJECTED = "REJECTED", "Offer Rejected"
        CLOSED = "CLOSED", "Closed"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="prospective_profile",
    )

    applicant_id = models.CharField(
        max_length=24,
        unique=True,
        blank=True,
        help_text="System-generated Applicant ID (used in filenames and references).",
        validators=[RegexValidator(r"^[A-Z0-9\-]+$", "Only A–Z, 0–9 and hyphen allowed.")],
    )

    # Basic bio
    title = models.CharField(max_length=32, blank=True)
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    other_names = models.CharField(max_length=120, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    dob = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="people/prospective/photos/", blank=True, null=True)

    # Address (optional FKs to geo)
    address_line1 = models.CharField(max_length=160, blank=True)
    address_line2 = models.CharField(max_length=160, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    if Country is not None:
        country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospectives")
    else:
        country = models.ForeignKey("core.Country", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    if State is not None:
        state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospectives")
    else:
        state = models.ForeignKey("core.State", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    if County is not None:
        county = models.ForeignKey(County, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospectives")
    else:
        county = models.ForeignKey("core.County", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    if City is not None:
        city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospectives")
    else:
        city = models.ForeignKey("core.City", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    # Up to three programme choices
    if Program is not None:
        choice1 = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospective_choice1")
        choice2 = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospective_choice2")
        choice3 = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospective_choice3")
    else:
        choice1 = models.ForeignKey("academics.Program", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
        choice2 = models.ForeignKey("academics.Program", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
        choice3 = models.ForeignKey("academics.Program", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    status = models.CharField(max_length=12, choices=PortalStatus.choices, default=PortalStatus.ACTIVE)

    # Portal controls
    is_locked = models.BooleanField(default=False, help_text="Lock to prevent user edits.")
    can_submit = models.BooleanField(default=True, help_text="If false, blocks application submission.")
    last_submitted_at = models.DateTimeField(null=True, blank=True)

    # Audit & misc
    extra = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        indexes = [
            models.Index(fields=["applicant_id"]),
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["last_name", "first_name"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user"], name="uniq_prospectiveprofile_user"),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} [{self.applicant_id or 'NEW'}]"

    @property
    def full_name(self) -> str:
        parts = [
            self.title,
            self.first_name or self.user.first_name,
            self.other_names,
            self.last_name or self.user.last_name,
        ]
        name = " ".join(p for p in parts if p).strip()
        return name or self.user.get_username()

    def get_absolute_url(self) -> str:
        return reverse("people:prospective_detail", kwargs={"pk": self.pk})

    def can_user_edit(self, acting_user) -> bool:
        return not self.is_locked and (acting_user.is_superuser or acting_user == self.user)

    # ---------- ID generation & lifecycle ----------
    def ensure_applicant_id(self, *, force: bool = False) -> None:
        """Generate applicant_id once. Uses DOB + name + created_at hash."""
        if self.applicant_id and not force:
            return
        base_name = " ".join([self.first_name or "", self.other_names or "", self.last_name or ""]).strip() or self.user.get_username()
        new_id = _make_applicant_id(dob=self.dob, full_name=base_name, created_at=self.created_at or timezone.now())
        # Guarantee uniqueness in DB
        candidate = new_id
        i = 1
        while ProspectiveProfile.objects.filter(applicant_id=candidate).exclude(pk=self.pk).exists():
            i += 1
            candidate = f"{new_id}-{i}"
        self.applicant_id = candidate

    def save(self, *args, **kwargs):
        creating = self.pk is None
        if creating and not self.created_at:
            # created_at is auto, but in-memory value not set until after save;
            # save first, then compute ID and update.
            super().save(*args, **kwargs)
            self.refresh_from_db()
            self.ensure_applicant_id(force=True)
            super().save(update_fields=["applicant_id", "updated_at"])
            return
        # Update path
        if not self.applicant_id:
            self.ensure_applicant_id()
        super().save(*args, **kwargs)

    # ---------- Submission helpers ----------
    def mark_submitted(self) -> None:
        self.status = self.PortalStatus.SUBMITTED
        self.last_submitted_at = timezone.now()
        self.save(update_fields=["status", "last_submitted_at", "updated_at"])

    def can_promote_to_student(self) -> bool:
        return self.status in {self.PortalStatus.ACCEPTED, self.PortalStatus.OFFERED}

    # File naming utility for uploaded docs (uses ID + full name)
    def make_upload_basename(self, suffix: str = "doc") -> str:
        safe_name = _letters_only(self.full_name, 16) or "APPLICANT"
        return f"{self.applicant_id}-{safe_name}.{suffix.lower()}"
