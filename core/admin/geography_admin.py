from __future__ import annotations

from django.contrib import admin

from core.models.geography import State, County, City, Campus


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "country", "is_active")
    list_display_links = ("name",)
    list_filter = ("country", "is_active")
    search_fields = ("name", "code", "country")
    fieldsets = (
        (None, {"fields": (("name", "code"), ("country", "is_active"))}),
    )


@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ("name", "state", "code", "is_active")
    list_display_links = ("name",)
    list_filter = ("state", "is_active")
    search_fields = ("name", "code", "state__name")
    fieldsets = (
        (None, {"fields": ("state", ("name", "code"), "is_active")}),
    )


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "county", "state", "population", "is_active")
    list_display_links = ("name",)
    list_filter = ("state", "is_active")
    search_fields = ("name", "county__name", "state__name")
    fieldsets = (
        (None, {"fields": ("county", "state", "name", "slug", "is_active")}),
        ("Geo", {"fields": (("latitude", "longitude"), ("elevation_m", "population")), "classes": ("collapse",)}),
    )


@admin.register(Campus)
class CampusAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "code", "is_main_campus", "is_active")
    list_display_links = ("name",)
    list_filter = ("is_main_campus", "is_active", "city__state")
    search_fields = ("name", "code", "city__name", "city__state__name")
    fieldsets = (
        (None, {"fields": ("city", ("name", "code"), ("address",), ("is_main_campus", "is_active"))}),
    )
