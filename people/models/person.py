# people/models/person.py
from __future__ import annotations

from typing import Optional
from django.conf import settings
from django.core.validators import RegexValidator, MinLengthValidator
from django.db import models
from django.urls import reverse


# Be resilient if geography is not loaded yet
try:
    from core.models.geography import Country, State, County, City  # type: ignore
except Exception:
    Country = State = County = City = None  # type: ignore


class Person(models.Model):
    """Canonical identity record linked 1:1 with a Django user.
    Other profiles (Prospective/Student/Staff/Alumni) can reference or mirror fields from here.
    """

    class Gender(models.TextChoices):
        MALE = "M", "Male"
        FEMALE = "F", "Female"
        OTHER = "O", "Other"
        UNDISCLOSED = "U", "Prefer not to say"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="person",
    )

    # Names (kept here for quick rendering across dashboards)
    title = models.CharField(max_length=32, blank=True)
    first_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    other_names = models.CharField(max_length=120, blank=True)

    gender = models.CharField(max_length=1, choices=Gender.choices, blank=True)
    dob = models.DateField(null=True, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True, validators=[MinLengthValidator(7)])
    photo = models.ImageField(upload_to="people/person/photos/", blank=True, null=True)

    # Address block
    address_line1 = models.CharField(max_length=160, blank=True)
    address_line2 = models.CharField(max_length=160, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    if Country is not None:
        country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True, related_name="people")
    else:
        country = models.ForeignKey("core.Country", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    if State is not None:
        state = models.ForeignKey(State, on_delete=models.SET_NULL, null=True, blank=True, related_name="people")
    else:
        state = models.ForeignKey("core.State", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    if County is not None:
        county = models.ForeignKey(County, on_delete=models.SET_NULL, null=True, blank=True, related_name="people")
    else:
        county = models.ForeignKey("core.County", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore
    if City is not None:
        city = models.ForeignKey(City, on_delete=models.SET_NULL, null=True, blank=True, related_name="people")
    else:
        city = models.ForeignKey("core.City", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")  # type: ignore

    # IDs
    national_id = models.CharField(
        max_length=64, blank=True, db_index=True,
        validators=[RegexValidator(r"^[A-Za-z0-9\-\.\/]+$", "Only letters, digits and -./ allowed.")],
        help_text="Government ID / NIN / SSN (optional, do not expose publicly).",
    )

    is_locked = models.BooleanField(default=False, help_text="Prevents self-edit in profile UIs.")
    extra = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name", "pk"]
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["email"]),
            models.Index(fields=["national_id"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user"], name="uniq_person_user"),
        ]

    def __str__(self) -> str:
        return self.full_name or self.user.get_username()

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
        return reverse("people:person_detail", kwargs={"pk": self.pk})

    def can_user_edit(self, acting_user) -> bool:
        return not self.is_locked and (acting_user.is_superuser or acting_user == self.user)

    # Convenience
    def primary_email(self) -> str:
        return self.email or self.user.email or ""
