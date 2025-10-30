from django.contrib import admin

try:
    from exams.models import Exam, ProctorSession  # type: ignore
except Exception:
    Exam = ProctorSession = None  # type: ignore

if Exam is not None:
    class ProctorInline(admin.TabularInline):
        model = ProctorSession
        extra = 0
        classes = ("collapse",)
        show_change_link = True

    @admin.register(Exam)
    class ExamAdmin(admin.ModelAdmin):
        list_display = ("title", "course", "term", "starts_at", "is_published")
        list_display_links = ("title",)
        list_filter = ("is_published", "term")
        search_fields = ("title", "course__code", "course__title")
        list_select_related = ("course", "term")
        date_hierarchy = "starts_at"
        fieldsets = (
            (None, {"fields": ("title", ("course", "term"), ("starts_at", "ends_at"), "location", "is_published")}),
        )
        inlines = [ProctorInline]

if ProctorSession is not None:
    @admin.register(ProctorSession)
    class ProctorSessionAdmin(admin.ModelAdmin):
        list_display = ("exam", "proctor", "started_at", "ended_at")
        list_display_links = ("exam",)
        list_filter = ("exam",)
        search_fields = ("exam__title", "proctor__username", "proctor__email")

# Register your models here.
