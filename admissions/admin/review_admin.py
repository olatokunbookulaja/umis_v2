from __future__ import annotations

from django.contrib import admin

from admissions.models import ApplicationReview


@admin.register(ApplicationReview)
class ApplicationReviewAdmin(admin.ModelAdmin):
    list_display = ("application", "is_complete", "has_required_docs", "is_eligible", "reviewed_by", "reviewed_at")
    list_display_links = ("application",)
    list_filter = ("is_complete", "has_required_docs", "is_eligible")
    search_fields = ("application__reference", "notes")
    fieldsets = (
        (None, {"fields": ("application", ("is_complete", "has_required_docs", "is_eligible"))}),
        ("Notes", {"fields": ("notes",), "classes": ("collapse",)}),
        ("Review", {"fields": ("reviewed_by", "reviewed_at"), "classes": ("collapse",)}),
    )
