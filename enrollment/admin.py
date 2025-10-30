from __future__ import annotations

from django.contrib import admin

from .models import Enrollment


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "section", "is_active", "added_at")
    list_filter = ("is_active",)
    search_fields = ("student__user__username", "section__course__code", "section__course__title")

