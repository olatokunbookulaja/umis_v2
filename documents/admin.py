from __future__ import annotations

from django.contrib import admin

from .models import DocumentTemplate, GeneratedDocument


@admin.register(DocumentTemplate)
class DocumentTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "type", "is_active")
    list_filter = ("type", "is_active")
    search_fields = ("name", "code")


@admin.register(GeneratedDocument)
class GeneratedDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "template", "content_type", "object_id", "created_at")
    list_filter = ("content_type", "template")
    search_fields = ("object_id",)
    readonly_fields = ("created_at",)

