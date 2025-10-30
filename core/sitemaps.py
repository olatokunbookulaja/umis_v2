from __future__ import annotations

from django.contrib.sitemaps import Sitemap

try:
    from research.models import Project, Publication  # type: ignore
except Exception:
    Project = Publication = None  # type: ignore
try:
    from lms.models import Assignment  # type: ignore
except Exception:
    Assignment = None  # type: ignore
try:
    from exams.models import Exam  # type: ignore
except Exception:
    Exam = None  # type: ignore
try:
    from communications.models import Post, Event  # type: ignore
except Exception:
    Post = Event = None  # type: ignore


class ProjectSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.5

    def items(self):
        if Project is None:
            return []
        return Project.objects.all()

    def lastmod(self, obj):
        return getattr(obj, "updated_at", None)


class PublicationSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.4

    def items(self):
        if Publication is None:
            return []
        return Publication.objects.all()

    def lastmod(self, obj):
        return getattr(obj, "updated_at", None)


class AssignmentsSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.4

    def items(self):
        if Assignment is None:
            return []
        return Assignment.objects.all()

    def lastmod(self, obj):
        return getattr(obj, "updated_at", None)


class ExamsSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.4

    def items(self):
        if Exam is None:
            return []
        return Exam.objects.all()

    def lastmod(self, obj):
        return getattr(obj, "updated_at", None)


class PostSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.5

    def items(self):
        if Post is None:
            return []
        return Post.objects.filter(is_published=True)

    def lastmod(self, obj):
        return getattr(obj, "published_at", None)


class EventSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.5

    def items(self):
        if Event is None:
            return []
        return Event.objects.filter(is_published=True)

    def lastmod(self, obj):
        return getattr(obj, "starts_at", None)


class NewsIndexSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.3

    def items(self):
        return ["/news/"]

    def location(self, item):
        return item


class EventsIndexSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.3

    def items(self):
        return ["/events/"]

    def location(self, item):
        return item


sitemaps = {
    "projects": ProjectSitemap,
    "publications": PublicationSitemap,
    "assignments": AssignmentsSitemap,
    "exams": ExamsSitemap,
    "posts": PostSitemap,
    "events": EventSitemap,
}
