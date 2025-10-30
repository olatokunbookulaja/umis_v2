# people/apps.py
from __future__ import annotations

from django.apps import AppConfig


class PeopleConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "people"
    verbose_name = "People & Profiles"

    def ready(self):
        """
        Register models with the global search *after* the app registry is ready,
        and wire optional signals. Wrapped in try/except so this file never blocks
        migrations or tests if dependencies aren't loaded yet.
        """
        try:
            from core.models.search import register, ModelSpec

            # Lazy imports avoid AppRegistryNotReady/circulars during startup
            from .models.person import Person
            from .models.profile_prospective import ProspectiveProfile
            # If you have these, they’ll be registered too (safe to fail if missing)
            try:
                from .models.profile_student import StudentProfile  # type: ignore
            except Exception:
                StudentProfile = None  # type: ignore
            try:
                from .models.profile_staff import StaffProfile  # type: ignore
            except Exception:
                StaffProfile = None  # type: ignore
            try:
                from .models.profile_alumni import AlumniProfile  # type: ignore
            except Exception:
                AlumniProfile = None  # type: ignore

            # Minimal privacy guard: owner or staff can see personal profile items
            def _owner_or_staff(obj, user) -> bool:
                if not user or not user.is_authenticated:
                    return False
                if user.is_superuser or user.is_staff:
                    return True
                # Most profile models have a `user` FK
                return getattr(obj, "user_id", None) == getattr(user, "id", None)

            # Public-ish staff directory? If you prefer to keep staff hidden,
            # pass perms_func=_owner_or_staff for StaffProfile too.
            register(ModelSpec(model=Person, title_field="full_name", perms_func=_owner_or_staff))
            register(ModelSpec(model=ProspectiveProfile, title_field="full_name", perms_func=_owner_or_staff))

            if StudentProfile is not None:
                register(ModelSpec(model=StudentProfile, title_field="full_name", perms_func=_owner_or_staff))
            if StaffProfile is not None:
                register(ModelSpec(model=StaffProfile, title_field="full_name"))  # or perms_func=_owner_or_staff
            if AlumniProfile is not None:
                register(ModelSpec(model=AlumniProfile, title_field="full_name"))
        except Exception:
            # Never crash app startup because search/registrations failed
            pass

        # Optionally load signals (group auto-assignment, name sync, etc.)
        try:
            from . import signals  # noqa: F401
        except Exception:
            pass
