from __future__ import annotations

from django.contrib import admin

try:
    from analytics.models import Metric  # type: ignore
except Exception:
    Metric = None  # type: ignore

if Metric is not None:
    @admin.register(Metric)
    class MetricAdmin(admin.ModelAdmin):
        list_display = ("name", "value", "recorded_at")
        list_display_links = ("name",)
        list_filter = ("name", "recorded_at")
        search_fields = ("name",)
        date_hierarchy = "recorded_at"
