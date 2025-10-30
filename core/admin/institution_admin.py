# core/admin/institution_admin.py
from django.contrib import admin, messages
from django.utils.translation import gettext_lazy as _
from .models import Institution

@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "created_at", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (_("Identity"), {"fields": ("name", "slug", "is_active")}),
        (_("Branding"), {"fields": ("logo",)}),
        (_("About"), {"fields": ("about_html",)}),
        (_("Timestamps"), {"fields": ("created_at", "updated_at")}),
    )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        messages.success(request, _("Institution saved successfully."))
