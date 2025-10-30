from django.contrib import admin

try:
    from results.models import Result, Transcript  # type: ignore
except Exception:
    Result = Transcript = None  # type: ignore

if Result is not None:
    @admin.register(Result)
    class ResultAdmin(admin.ModelAdmin):
        list_display = ("student", "course", "term", "score", "grade")
        list_display_links = ("student",)
        list_filter = ("term", "grade")
        search_fields = ("student__last_name", "student__first_name", "course__code", "course__title")
        list_select_related = ("student", "course", "term")
        fieldsets = (
            (None, {"fields": ("student", ("course", "term"), ("score", "grade"))}),
        )

if Transcript is not None:
    @admin.register(Transcript)
    class TranscriptAdmin(admin.ModelAdmin):
        list_display = ("student", "created_at")
        list_display_links = ("student",)
        list_filter = ("created_at",)
        search_fields = ("student__last_name", "student__first_name")
        readonly_fields = ("created_at",)

# Register your models here.
