from django.contrib import admin

try:
    from lms.models import Assignment, Submission, GradeItem  # type: ignore
except Exception:
    Assignment = Submission = GradeItem = None  # type: ignore

if Assignment is not None:
    class SubmissionInline(admin.TabularInline):
        model = Submission
        extra = 0
        classes = ("collapse",)
        show_change_link = True

    @admin.register(Assignment)
    class AssignmentAdmin(admin.ModelAdmin):
        list_display = ("title", "course", "due_at", "is_published", "created_at")
        list_display_links = ("title",)
        list_filter = ("is_published",)
        search_fields = ("title", "course__code", "course__title")
        readonly_fields = ("created_at", "updated_at")
        list_select_related = ("course",)
        date_hierarchy = "created_at"
        fieldsets = (
            (None, {"fields": ("course", "title", ("is_published", "due_at"))}),
            ("Body", {"fields": ("description",), "classes": ("collapse",)}),
            ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
        )
        inlines = [SubmissionInline]

if Submission is not None:
    @admin.register(Submission)
    class SubmissionAdmin(admin.ModelAdmin):
        list_display = ("assignment", "user", "submitted_at", "score")
        list_display_links = ("assignment",)
        list_filter = ("assignment",)
        search_fields = ("assignment__title", "user__username", "user__email")
        readonly_fields = ("submitted_at",)

if GradeItem is not None:
    @admin.register(GradeItem)
    class GradeItemAdmin(admin.ModelAdmin):
        list_display = ("assignment", "max_score", "weight")
        list_display_links = ("assignment",)
        list_filter = ("assignment",)
        search_fields = ("assignment__title",)
        list_select_related = ("assignment",)

# Register your models here.
