from __future__ import annotations

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower
from django.urls import reverse, NoReverseMatch
from django.utils.translation import gettext_lazy as _

try:
    from .cycle import AdmissionCycle  # type: ignore
except Exception:
    AdmissionCycle = None  # type: ignore

try:
    from people.models.profile_prospective import ProspectiveProfile  # type: ignore
except Exception:
    ProspectiveProfile = None  # type: ignore

try:
    from academics.models.program import Program  # type: ignore
except Exception:
    Program = None  # type: ignore


def _ref_validator():
    return RegexValidator(r"^[A-Z0-9\-]+$", _("Reference should be A–Z, 0–9 and hyphen only."))


class Application(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", _("Draft")
        SUBMITTED = "SUBMITTED", _("Submitted")
        UNDER_REVIEW = "UNDER_REVIEW", _("Under review")
        OFFERED = "OFFERED", _("Offered")
        REJECTED = "REJECTED", _("Rejected")
        WITHDRAWN = "WITHDRAWN", _("Withdrawn")
        ACCEPTED = "ACCEPTED", _("Offer accepted")
        REJECTED_OFFER = "REJECTED_OFFER", _("Offer rejected")
        DEFERRED = "DEFERRED", _("Offer deferred")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications")

    if ProspectiveProfile is not None:
        profile = models.ForeignKey(ProspectiveProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="applications")
    else:
        profile = models.ForeignKey("people.ProspectiveProfile", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    if AdmissionCycle is not None:
        cycle = models.ForeignKey(AdmissionCycle, on_delete=models.PROTECT, related_name="applications")
    else:
        cycle = models.ForeignKey("admissions.AdmissionCycle", on_delete=models.PROTECT, related_name="+")  # type: ignore

    reference = models.CharField(max_length=20, unique=True, validators=[_ref_validator()])
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    submitted_at = models.DateTimeField(null=True, blank=True)
    last_progress = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            UniqueConstraint(Lower("reference"), name="uniq_application_reference_ci"),
        ]
        indexes = [
            models.Index("cycle", name="idx_app_cycle"),
            models.Index("status", name="idx_app_status"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.reference}"

    def get_absolute_url(self) -> str:
        try:
            return reverse("admissions:application_detail", kwargs={"reference": self.reference})
        except NoReverseMatch:
            return reverse("core:home")

    @property
    def applicant_name(self) -> str:
        if getattr(self, "profile", None) and hasattr(self.profile, "full_name"):
            return self.profile.full_name
        if hasattr(self.user, "get_full_name"):
            return self.user.get_full_name() or self.user.get_username()
        return self.user.get_username()


class ProgramChoice(models.Model):
    if Program is not None:
        program = models.ForeignKey(Program, on_delete=models.PROTECT, related_name="choices")
    else:
        program = models.ForeignKey("academics.Program", on_delete=models.PROTECT, related_name="+")  # type: ignore

    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="choices")
    rank = models.PositiveSmallIntegerField(help_text=_("1 for first choice, 2 for second, 3 for third"))

    class Meta:
        ordering = ["application", "rank"]
        constraints = [
            UniqueConstraint("application", "rank", name="uniq_choice_rank_per_app"),
            UniqueConstraint("application", "program", name="uniq_choice_program_per_app"),
        ]
        indexes = [
            models.Index("application", name="idx_choice_app"),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.application.reference}#{self.rank}"

