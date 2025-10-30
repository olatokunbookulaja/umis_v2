from django.contrib import admin

try:
    from service_desk.models import Request, Asset, RequestComment  # type: ignore
except Exception:
    Request = Asset = RequestComment = None  # type: ignore

if Request is not None:
    @admin.register(Request)
    class RequestAdmin(admin.ModelAdmin):
        list_display = ("subject", "user", "status", "priority", "assigned_to", "created_at")
        list_display_links = ("subject",)
        list_filter = ("status", "priority")
        search_fields = ("subject", "user__username", "user__email")
        readonly_fields = ("created_at", "updated_at")
        fieldsets = (
            (None, {"fields": ("subject", ("user", "assigned_to"), ("status", "priority"))}),
            ("Body", {"fields": ("body",), "classes": ("collapse",)}),
            ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
        )

if Asset is not None:
    @admin.register(Asset)
    class AssetAdmin(admin.ModelAdmin):
        list_display = ("name", "serial", "location", "is_active")
        list_display_links = ("name",)
        list_filter = ("is_active",)
        search_fields = ("name", "serial", "location")
        fieldsets = (
            (None, {"fields": ("name", ("serial", "location"), "is_active")}),
        )

if RequestComment is not None:
    @admin.register(RequestComment)
    class RequestCommentAdmin(admin.ModelAdmin):
        list_display = ("request", "user", "created_at")
        list_display_links = ("request",)
        list_filter = ("created_at",)
        search_fields = ("request__subject", "user__username", "user__email", "body")
        readonly_fields = ("created_at",)
        fieldsets = (
            (None, {"fields": ("request", "user", "body")}),
            ("Meta", {"fields": ("created_at",), "classes": ("collapse",)}),
        )
