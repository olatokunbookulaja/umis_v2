from django.contrib import admin
from django.utils import timezone

try:
    from communications.models import Post, Event  # type: ignore
except Exception:
    Post = Event = None  # type: ignore

if Post is not None:
    @admin.register(Post)
    class PostAdmin(admin.ModelAdmin):
        list_display = ("title", "is_published", "published_at")
        list_display_links = ("title",)
        list_filter = ("is_published", "is_featured")
        search_fields = ("title", "body")
        fieldsets = (
            (None, {"fields": ("title", ("is_published", "published_at"), ("is_featured", "featured_priority"))}),
            ("Body", {"fields": ("body",), "classes": ("collapse",)}),
        )
        actions = ("action_publish", "action_unpublish", "action_feature", "action_unfeature")

        @admin.action(description="Publish selected posts")
        def action_publish(self, request, queryset):
            n = 0
            for p in queryset:
                p.is_published = True
                if not p.published_at:
                    p.published_at = timezone.now()
                p.save(update_fields=["is_published", "published_at"])
                n += 1
            self.message_user(request, f"Published {n} post(s)")

        @admin.action(description="Unpublish selected posts")
        def action_unpublish(self, request, queryset):
            n = queryset.update(is_published=False)
            self.message_user(request, f"Unpublished {n} post(s)")

        @admin.action(description="Mark selected posts as featured")
        def action_feature(self, request, queryset):
            n = queryset.update(is_featured=True)
            self.message_user(request, f"Featured {n} post(s)")

        @admin.action(description="Remove featured mark from selected posts")
        def action_unfeature(self, request, queryset):
            n = queryset.update(is_featured=False)
            self.message_user(request, f"Unfeatured {n} post(s)")

if Event is not None:
    @admin.register(Event)
    class EventAdmin(admin.ModelAdmin):
        list_display = ("title", "starts_at", "is_published")
        list_display_links = ("title",)
        list_filter = ("is_published", "is_featured")
        search_fields = ("title",)
        fieldsets = (
            (None, {"fields": ("title", ("starts_at", "ends_at"), "is_published", ("is_featured", "featured_priority"))}),
            ("Description", {"fields": ("description",), "classes": ("collapse",)}),
        )
        actions = ("action_publish", "action_unpublish", "action_feature", "action_unfeature")

        @admin.action(description="Publish selected events")
        def action_publish(self, request, queryset):
            n = queryset.update(is_published=True)
            self.message_user(request, f"Published {n} event(s)")

        @admin.action(description="Unpublish selected events")
        def action_unpublish(self, request, queryset):
            n = queryset.update(is_published=False)
            self.message_user(request, f"Unpublished {n} event(s)")

        @admin.action(description="Mark selected events as featured")
        def action_feature(self, request, queryset):
            n = queryset.update(is_featured=True)
            self.message_user(request, f"Featured {n} event(s)")

        @admin.action(description="Remove featured mark from selected events")
        def action_unfeature(self, request, queryset):
            n = queryset.update(is_featured=False)
            self.message_user(request, f"Unfeatured {n} event(s)")
