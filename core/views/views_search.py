# core/views/views_search.py
# core/views_search.py
from __future__ import annotations

from dataclasses import asdict
from typing import List

from django.conf import settings
from django.core.cache import cache
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils.html import strip_tags
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET
from django.views.generic import DetailView

from core.models.search import SearchIndex, search as search_api
from core.utils.search_utils import sanitize_query, RATE_LIMIT_KEY, RATE_LIMIT_PER_MINUTE, rate_limited


def _rate_limit_key(request: HttpRequest) -> str:
    ip = request.META.get("REMOTE_ADDR") or "unknown"
    return RATE_LIMIT_KEY.format(ip=ip)


@require_GET
def search(request: HttpRequest) -> HttpResponse:
    """
    HTML results page. Uses the public search() API (Postgres FTS if ready, fallback to icontains).
    """
    q_raw = (request.GET.get("q") or "").strip()
    q = sanitize_query(q_raw)
    context = {"query": q, "results": [], "too_short": False, "rate_limited": False}

    # Rate-limit (very light: per-IP, per-minute)
    if rate_limited(_rate_limit_key(request)):
        context["rate_limited"] = True
        return render(request, "core/search/search.html", context, status=429)

    # Minimum query length
    min_len = getattr(settings, "SEARCH_MIN_LEN", 2)
    if len(q) < min_len:
        context["too_short"] = True
        return render(request, "core/search/search.html", context, status=200)

    results = search_api(q, limit=int(getattr(settings, "SEARCH_LIMIT", 24)), user=request.user)
    context["results"] = results
    return render(request, "core/search/search.html", context)


@require_GET
def search_suggest(request: HttpRequest) -> JsonResponse:
    """
    Lightweight JSON suggest endpoint for autosuggest dropdowns.
    Returns [{title, url, snippet}] (no rank).
    """
    q_raw = (request.GET.get("q") or "").strip()
    q = sanitize_query(q_raw)

    if rate_limited(_rate_limit_key(request)):
        return JsonResponse({"error": "rate_limited"}, status=429)

    min_len = getattr(settings, "SEARCH_MIN_LEN", 2)
    if len(q) < min_len:
        return JsonResponse({"items": []})

    res = search_api(q, limit=int(getattr(settings, "SEARCH_SUGGEST_LIMIT", 8)), user=request.user)
    items = [{"title": r.title, "url": r.url, "snippet": (r.snippet or "")} for r in res]
    return JsonResponse({"items": items})


class SearchIndexDetailView(DetailView):
    """
    Fallback detail page if something resolves to a SearchIndex without object URL.
    Typically not needed when your indexed models implement get_absolute_url().
    """
    model = SearchIndex
    template_name = "core/search/search_detail.html"

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        # Redirect if the content_object has a URL
        try:
            if hasattr(obj.content_object, "get_absolute_url"):
                # Let the template link to it; we don't auto-redirect to keep it simple.
                return obj
        except Exception:
            pass
        return obj
