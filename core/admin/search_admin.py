# core/admin/search_admin.py
from __future__ import annotations

from django.contrib import admin, messages
from django.db import connection
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from core.models.search import SearchIndex
from core.utils.search_indexing import rebuild_index, update_index_for_instance


@admin.register(SearchIndex)
class SearchIndexAdmin(admin.ModelAdmin):
    list_display = ("title", "content_type", "object_id", "linked_object", "updated_at")
    list_display_links = ("title",)
    list_filter = ("content_type",)
    search_fields = ("title", "body")
    readonly_fields = ("created_at", "updated_at", "search_vector")
    actions = ("action_rebuild_index", "action_reindex_selected")
    fieldsets = (
        (None, {"fields": ("title", "content_type", "object_id")}),
        ("Advanced", {"fields": ("search_vector",), "classes": ("collapse",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

    def linked_object(self, obj):
        try:
            url = obj.get_absolute_url()
            return format_html('<a href="{}" target="_blank">{}</a>', url, _("Open"))
        except Exception:
            return "-"

    @admin.action(description=_("Rebuild entire search index (may take time)"))
    def action_rebuild_index(self, request, queryset):
        count = rebuild_index()
        self.message_user(request, _(f"Rebuilt search index: {count} items."), messages.SUCCESS)

    @admin.action(description=_("Reindex selected rows"))
    def action_reindex_selected(self, request, queryset):
        n = 0
        for idx in queryset:
            try:
                obj = idx.content_object
                if obj:
                    update_index_for_instance(obj)
                    n += 1
            except Exception:
                continue
        self.message_user(request, _(f"Reindexed {n} item(s)."), messages.SUCCESS)
