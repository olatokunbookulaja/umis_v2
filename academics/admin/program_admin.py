from __future__ import annotations

from django.contrib import admin

from academics.models import Program, Course, Term, Section, Curriculum


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "department", "is_active")
    list_display_links = ("name",)
    list_filter = ("is_active",)
    search_fields = ("name", "code")
    fieldsets = (
        (None, {"fields": (("name", "code"), "department", "is_active")}),
        ("Description", {"fields": ("description",), "classes": ("collapse",)}),
    )


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "program", "units", "is_active")
    list_display_links = ("code", "title")
    list_filter = ("is_active", "program")
    search_fields = ("code", "title")
    fieldsets = (
        (None, {"fields": (("code", "title"), "program", ("units", "is_active"))}),
        ("Details", {"fields": ("outline", "description"), "classes": ("collapse",)}),
    )


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "starts_on", "ends_on", "is_current")
    list_filter = ("is_current",)
    search_fields = ("name", "code")
    fieldsets = (
        (None, {"fields": (("name", "code"), ("starts_on", "ends_on"), "is_current")}),
    )


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("course", "code", "term", "capacity", "is_active")
    list_filter = ("is_active", "term")
    search_fields = ("course__code", "course__title", "code")
    fieldsets = (
        (None, {"fields": ("course", ("term", "code"), ("capacity", "is_active"))}),
    )


@admin.register(Curriculum)
class CurriculumAdmin(admin.ModelAdmin):
    list_display = ("program", "version", "effective_from", "effective_to")
    search_fields = ("program__name", "version")
    fieldsets = (
        (None, {"fields": ("program", ("version",), ("effective_from", "effective_to"))}),
        ("Notes", {"fields": ("notes",), "classes": ("collapse",)}),
    )
