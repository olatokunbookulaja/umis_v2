from __future__ import annotations

from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission


DEFAULT_ROLES = [
    "AdmissionsStaff",
    "FinanceStaff",
    "AcademicStaff",
    "ServiceDeskAgent",
]


class Command(BaseCommand):
    help = "Create default Django groups (roles) and attach baseline permissions."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Reset groups to defaults (no permission removal)")

    def handle(self, *args, **options):
        created = 0
        for name in DEFAULT_ROLES:
            grp, was_created = Group.objects.get_or_create(name=name)
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Ensured {len(DEFAULT_ROLES)} roles, created {created}"))

        # Optional: attach minimal view permissions to roles; keep conservative by default
        # Example: AdmissionsStaff gets view permissions for admissions models
        try:
            admissions_perms = Permission.objects.filter(codename__startswith="view_", content_type__app_label="admissions")
            finance_perms = Permission.objects.filter(codename__startswith="view_", content_type__app_label="payments")
            academic_perms = Permission.objects.filter(codename__startswith="view_", content_type__app_label="academics")
            sd_perms = Permission.objects.filter(codename__startswith="view_", content_type__app_label="service_desk")
            Group.objects.get(name="AdmissionsStaff").permissions.add(*admissions_perms)
            Group.objects.get(name="FinanceStaff").permissions.add(*finance_perms)
            Group.objects.get(name="AcademicStaff").permissions.add(*academic_perms)
            Group.objects.get(name="ServiceDeskAgent").permissions.add(*sd_perms)
        except Exception:
            # If permissions not migrated yet, skip silently
            pass

        self.stdout.write(self.style.SUCCESS("Role seeding complete"))

