from django.contrib import admin

try:
    from research.models import Grant, Project, Publication  # type: ignore
except Exception:
    Grant = Project = Publication = None  # type: ignore

if Grant is not None:
    @admin.register(Grant)
    class GrantAdmin(admin.ModelAdmin):
        list_display = ("title", "amount", "principal_investigator", "starts_on", "ends_on")
        list_display_links = ("title",)
        list_filter = ("starts_on", "ends_on")
        search_fields = ("title", "principal_investigator__username", "principal_investigator__email")
        fieldsets = (
            (None, {"fields": ("title", ("amount",), "principal_investigator")}),
            ("Dates", {"fields": ("starts_on", "ends_on"), "classes": ("collapse",)}),
        )

if Project is not None:
    @admin.register(Project)
    class ProjectAdmin(admin.ModelAdmin):
        list_display = ("title", "grant", "status", "starts_on", "ends_on")
        list_display_links = ("title",)
        list_filter = ("status",)
        search_fields = ("title", "grant__title")
        list_select_related = ("grant",)
        fieldsets = (
            (None, {"fields": ("title", ("grant", "status"))}),
            ("Dates", {"fields": ("starts_on", "ends_on"), "classes": ("collapse",)}),
        )

if Publication is not None:
    @admin.register(Publication)
    class PublicationAdmin(admin.ModelAdmin):
        list_display = ("title", "doi", "published_on")
        list_display_links = ("title",)
        list_filter = ("published_on",)
        search_fields = ("title", "doi")
        fieldsets = (
            (None, {"fields": ("title", "doi", "published_on")}),
        )

# Register your models here.
