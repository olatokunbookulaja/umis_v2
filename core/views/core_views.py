#core/views/core_views.py
# core/views.py (stubs – safe to remove when you implement real views)
from django.views.generic import TemplateView, ListView, DetailView
from django.utils.translation import gettext_lazy as _
from django.http import Http404

from core.models import Institution

# Try import of real models (kept guarded to avoid startup issues during early dev)
try:
    from academics.models import Program as Programme  # type: ignore
    from academics.models import Course  # type: ignore
except Exception:
    Programme = None  # type: ignore
    Course = None  # type: ignore

try:
    from communications.models import Post as NewsArticle  # type: ignore
    from communications.models import Event as AcademicEvent  # type: ignore
except Exception:
    NewsArticle = None  # type: ignore
    AcademicEvent = None  # type: ignore


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        latest_news = []
        upcoming_events = []
        try:
            if NewsArticle is not None:
                latest_news = list(NewsArticle.objects.filter(is_published=True).order_by("-published_at")[:5])
        except Exception:
            latest_news = []
        try:
            if AcademicEvent is not None:
                upcoming_events = list(AcademicEvent.objects.filter(is_published=True).order_by("starts_at")[:5])
        except Exception:
            upcoming_events = []
        ctx.update({
            "latest_news": latest_news,
            "upcoming_events": upcoming_events,
        })
        return ctx


class SearchView(TemplateView):
    template_name = "core/search.html"


class ProgrammeListView(ListView):
    template_name = "core/programmes.html"
    paginate_by = 24

    def get_queryset(self):
        if Programme is None:
            return []
        return Programme.objects.select_related("department").order_by("name")


class ProgrammeDetailView(DetailView):
    template_name = "core/programme_detail.html"

    def get_object(self, queryset=None):
        if Programme is None:
            raise Http404(_("Programme model is not available."))
        return Programme.objects.select_related("department").get(slug=self.kwargs["slug"])


class CourseListView(ListView):
    template_name = "core/courses.html"
    paginate_by = 50

    def get_queryset(self):
        if Course is None:
            return []
        return Course.objects.all().order_by("code")


class TuitionFeesView(TemplateView):
    template_name = "core/tuition_fees.html"


class NewsListView(ListView):
    template_name = "communications/post_list.html"
    paginate_by = 20

    def get_queryset(self):
        if NewsArticle is None:
            return []
        qs = NewsArticle.objects.filter(is_published=True).order_by("-published_at", "title")
        q = (self.request.GET.get("q") or "").strip()
        if q:
            from django.db.models import Q
            qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        return ctx


class EventListView(ListView):
    template_name = "communications/event_list.html"
    paginate_by = 20

    def get_queryset(self):
        if AcademicEvent is None:
            return []
        qs = AcademicEvent.objects.filter(is_published=True).order_by("-starts_at", "title")
        q = (self.request.GET.get("q") or "").strip()
        if q:
            from django.db.models import Q
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        return ctx


class FAQView(TemplateView):
    template_name = "core/faqs.html"


class ContactView(TemplateView):
    template_name = "core/contact.html"


class InstitutionDetailView(DetailView):
    template_name = "core/institution_detail.html"
    model = Institution
    slug_field = "slug"
    slug_url_kwarg = "slug"
