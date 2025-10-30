# core/urls.py
from __future__ import annotations

from django.urls import path, re_path, include
from django.views.generic import TemplateView
from django.views.decorators.cache import cache_control
from django.http import HttpResponse
from django.conf import settings

# Import your real views. If some aren’t implemented yet, see the stub section below.
from core.views.core_views import (
    HomeView,
    ProgrammeListView,
    ProgrammeDetailView,
    CourseListView,
    TuitionFeesView,
    NewsListView,
    EventListView,
    FAQView,
    ContactView,
    InstitutionDetailView,
)

app_name = "core"


# ----- Small, dependency-free helpers -----

# Lightweight robots.txt view (cache for 1h in production)
@cache_control(max_age=3600)
def robots_txt(_request):
    lines = [
        "User-Agent: *",
        # If you want to disallow admin: "Disallow: /admin/"
        "Allow: /",
        f"Sitemap: {getattr(settings, 'SITE_BASE_URL', '').rstrip('/')}/sitemap.xml" if getattr(settings, "SITE_BASE_URL", None) else "",
    ]
    return HttpResponse("\n".join([l for l in lines if l]).strip() + "\n", content_type="text/plain")


# Extremely simple health endpoint (no DB by default)
@cache_control(no_cache=True, no_store=True, must_revalidate=True)
def health(_request):
    # You can extend to include DB/Cache checks if needed.
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    # Core pages
    path("", HomeView.as_view(), name="home"),
    path("", include("core.urls_search")),
    path("", include("core.urls_geography")),  # states/counties/cities/campuses
    path("", include("core.urls_org")),        # faculties/departments/offices/committees

    # Programmes & Courses
    path("programmes/", ProgrammeListView.as_view(), name="programmes"),
    path("programmes/<slug:slug>/", ProgrammeDetailView.as_view(), name="programme_detail"),
    path("courses/", CourseListView.as_view(), name="courses"),
    path("tuition-fees/", TuitionFeesView.as_view(), name="tuition_fees"),

    # News & Events
    path("news/", NewsListView.as_view(), name="news"),
    path("events/", EventListView.as_view(), name="events"),

    # Static/Support pages
    path("faqs/", FAQView.as_view(), name="faqs"),
    path("contact/", ContactView.as_view(), name="contact"),

    # Institution pages
    # Preferred modern name:
    path("institution/<slug:slug>/", InstitutionDetailView.as_view(), name="institution_detail"),
    # Static About page for general info
    path("about/", TemplateView.as_view(template_name="core/about.html"), name="about_page"),
    # Back-compat route name for older links
    path("about/", TemplateView.as_view(template_name="core/about.html"), name="about"),

    # Ops/SEO
    path("robots.txt", robots_txt, name="robots_txt"),
    path("health/", health, name="health"),
]

# Optional: sitemap.xml (kept here for convenience). If you configure Django sitemaps,
# create a project-level route that includes this, or map it here via a small lambda.
if getattr(settings, "ENABLE_CORE_SITEMAP", False):
    # You’ll need a `core/sitemaps.py` with a `sitemaps` dict.
    from django.contrib.sitemaps.views import sitemap
    try:
        from core.sitemaps import sitemaps as core_sitemaps  # type: ignore
        urlpatterns += [
            path("sitemap.xml", cache_control(max_age=3600)(sitemap), {"sitemaps": core_sitemaps}, name="sitemap"),
        ]
    except Exception:
        # If sitemaps not wired yet, fall back to a minimal 204
        urlpatterns += [
            path("sitemap.xml", lambda r: HttpResponse(status=204), name="sitemap"),
        ]
else:
    # If you prefer a static 204 until sitemaps are ready:
    urlpatterns += [path("sitemap.xml", lambda r: HttpResponse(status=204), name="sitemap")]
