from __future__ import annotations

from django.views.generic import DetailView, ListView
from django.db.models import Q

from communications.models import Post, Event


class PostDetailView(DetailView):
    model = Post
    template_name = "communications/post_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"


class EventDetailView(DetailView):
    model = Event
    template_name = "communications/event_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"


class PostListView(ListView):
    model = Post
    template_name = "communications/post_list.html"
    context_object_name = "posts"
    paginate_by = 20

    def get_queryset(self):
        from django.utils import timezone
        qs = Post.objects.filter(is_published=True).order_by("-is_featured", "-featured_priority", "-published_at", "title")
        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))
        since = (self.request.GET.get("since") or "").strip()
        if since.endswith("d") and since[:-1].isdigit():
            days = int(since[:-1])
            qs = qs.filter(published_at__gte=timezone.now() - timezone.timedelta(days=days))
        featured = (self.request.GET.get("featured") or "").lower()
        if featured in {"1", "true", "yes", "on"}:
            qs = qs.filter(is_featured=True)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        return ctx


class EventListView(ListView):
    model = Event
    template_name = "communications/event_list.html"
    context_object_name = "events"
    paginate_by = 20

    def get_queryset(self):
        from django.utils import timezone
        qs = Event.objects.filter(is_published=True).order_by("-is_featured", "-featured_priority", "-starts_at", "title")
        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        since = (self.request.GET.get("since") or "").strip()
        if since.endswith("d") and since[:-1].isdigit():
            days = int(since[:-1])
            qs = qs.filter(starts_at__gte=timezone.now() - timezone.timedelta(days=days))
        featured = (self.request.GET.get("featured") or "").lower()
        if featured in {"1", "true", "yes", "on"}:
            qs = qs.filter(is_featured=True)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        return ctx
