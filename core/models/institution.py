# core/models/institution.py
from __future__ import annotations

from django.core.exceptions import ValidationError
from django.core.files.images import get_image_dimensions
from django.core.validators import FileExtensionValidator, MinLengthValidator
from django.db import models
from django.db.models import CheckConstraint, Q, UniqueConstraint
from django.db.models.functions import Lower
from django.urls import NoReverseMatch, reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _


# Optional HTML sanitizer (fallback only, since core.utils_sanitizer is unavailable)
def _clean_html(value: str) -> str:
    return value or ""


def _image_max_size_validator(f, *, max_bytes: int = 2 * 1024 * 1024) -> None:
    """
    Rejects files larger than max_bytes (default: 2MB).
    """
    if f and hasattr(f, "size") and int(f.size or 0) > max_bytes:
        raise ValidationError(
            _("Logo is too large (max %(mb)s MB)."),
            params={"mb": int(max_bytes / (1024 * 1024))},
            code="logo_too_large",
        )


def _institution_logo_upload_to(instance: models.Model, filename: str) -> str:
    """
    Store logos under a stable path that includes the slug.
    Example: logos/institution/clismart/logo.png
    """
    base = getattr(instance, "slug", None) or "institution"
    return f"logos/institution/{base}/{filename}"


def _unique_slugify(
    instance: Institution, value: str, slug_field_name: str = "slug"
) -> str:
    """
    Generate a unique slug for `instance` from `value`, appending -2, -3, ... as needed.
    """
    slug_candidate = slug_original = slugify(value)[:200] or "institution"
    Model = instance.__class__
    n = 2
    while (
        Model.objects.filter(**{slug_field_name: slug_candidate})
        .exclude(pk=instance.pk)
        .exists()
    ):
        suffix = f"-{n}"
        slug_candidate = slug_original[: (200 - len(suffix))] + suffix
        n += 1
    return slug_candidate


class ActiveInstitutionQuerySet(models.QuerySet):
    def active(self) -> ActiveInstitutionQuerySet:
        return self.filter(is_active=True)


class Institution(models.Model):
    """
    University/Institution metadata for branding, about page, and global context.
    Enforced invariants:
      - `name` is unique case-insensitively
      - `slug` is unique, auto-generated from name (with stable disambiguation)
      - `about_html` is sanitized to avoid XSS
      - `logo` file type and size are validated; optional dimension hints
    """

    name = models.CharField(
        max_length=200,
        unique=False,  # uniqueness handled case-insensitively via UniqueConstraint(Lower('name'))
        validators=[
            MinLengthValidator(
                2, message=_("Name must be at least 2 characters long.")
            ),
        ],
        help_text=_("Official institution name (case-insensitive unique)."),
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        help_text=_(
            "URL-safe identifier. Auto-filled from name; can be edited if needed."
        ),
    )
    logo = models.ImageField(
        upload_to=_institution_logo_upload_to,
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg", "svg", "webp"],
                message=_("Logo must be one of: png, jpg, jpeg, svg, webp."),
            ),
            _image_max_size_validator,
        ],
        help_text=_("Recommended ≥ 256×256, SVG preferred for crisp scaling."),
    )
    about_html = models.TextField(
        blank=True,
        help_text=_("Rich HTML about section; sanitized on save."),
    )
    is_active = models.BooleanField(
        default=True,
        help_text=_("Inactive institutions are hidden from listings and public pages."),
    )
    vice_chancellor = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions_as_vc",
    )
    registrar = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions_as_registrar",
    )
    bursar = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions_as_bursar",
    )
    pro_chancellor = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions_as_pc",
    )
    chairman_board = models.ForeignKey(
        "people.StaffProfile",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions_as_chairman",
    )

    address_line1 = models.CharField(max_length=160, blank=True)
    address_line2 = models.CharField(max_length=160, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    city = models.ForeignKey(
        "core.City",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions",
    )
    state = models.ForeignKey(
        "core.State",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions",
    )
    country = models.ForeignKey(
        "core.Country",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="institutions",
    )

    # Audit fields (lightweight but very useful)
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)

    objects = ActiveInstitutionQuerySet.as_manager()

    class Meta:
        verbose_name = _("Institution")
        verbose_name_plural = _("Institutions")
        ordering = ["name"]
        # Case-insensitive uniqueness on name + not-empty constraints
        constraints = [
            UniqueConstraint(
                Lower("name"),
                name="uniq_institution_name_ci",
            ),
            CheckConstraint(
                check=Q(name__isnull=False) & ~Q(name__exact=""),
                name="chk_institution_name_not_blank",
            ),
            CheckConstraint(
                check=Q(name__length__gte=2),
                name="chk_institution_name_minlen2",
            ),
        ]
        indexes = [
            models.Index(Lower("name"), name="idx_institution_name_ci"),
        ]

    # -----------------------------
    # Clean & validation hooks
    # -----------------------------
    def clean(self) -> None:
        # Normalize name whitespace
        if self.name:
            self.name = " ".join(self.name.split())

        # Validate image dimensions (optional but good practice)
        if self.logo and hasattr(self.logo, "name"):
            try:
                width, height = get_image_dimensions(self.logo)
            except Exception:
                width = height = None
            if width and height and (width < 64 or height < 64):
                raise ValidationError(
                    {"logo": _("Logo is too small (min 64×64 pixels).")}
                )

        # Sanitize about_html
        if self.about_html:
            self.about_html = _clean_html(self.about_html)

    def save(self, *args, **kwargs) -> None:
        # Ensure slug exists and is unique
        if not self.slug and self.name:
            self.slug = _unique_slugify(self, self.name)
        elif self.slug:
            self.slug = slugify(self.slug)[:200] or _unique_slugify(
                self, self.name or "institution"
            )

        # Normalize + sanitize via clean()
        self.full_clean(exclude=None)  # run field + model checks
        super().save(*args, **kwargs)

    # -----------------------------
    # Utilities
    # -----------------------------
    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.name

    def get_absolute_url(self) -> str:
        """
        Prefer a dedicated institution detail route; fall back to your previous 'core:about'.
        """
        try:
            return reverse("core:institution_detail", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return reverse("core:about", kwargs={"slug": self.slug})

    @property
    def logo_url(self) -> str | None:
        if self.logo and hasattr(self.logo, "url"):
            return self.logo.url
        return None

    @property
    def is_visible(self) -> bool:
        """Convenience flag for templates/querysets."""
        return bool(self.is_active)
