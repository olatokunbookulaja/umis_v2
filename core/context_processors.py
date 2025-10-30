# core/context_processors.py

from __future__ import annotations

from urllib.parse import urlparse

from django.conf import settings
from django.core.cache import cache
from django.utils.encoding import iri_to_uri
from django.utils.html import escape

# Optional: if you have a SiteSetting model, import it guardedly.
try:
    from core.models import SiteSetting  # adjust path if different
except Exception:  # pragma: no cover - model may not exist in some installs
    SiteSetting = None  # type: ignore[misc]


_CACHE_KEY_SITESettings = "umis:sitesettings:singleton"
_CACHE_TIMEOUT = 60 * 5  # 5 minutes; tweak as you wish


def _get_setting(name: str, default=None):
    """Safe settings getter with a sensible default."""
    return getattr(settings, name, default)


def _safe_background_style(url: str | None, request) -> str:
    """
    Build a safe inline CSS background-image style.
    Allows only:
      - absolute http/https URLs
      - root-relative paths (/media/... or /static/...)
    Everything else returns empty string to avoid CSS/JS injection.
    """
    if not url:
        return ""

    try:
        parsed = urlparse(url)
        # Absolute http(s)
        if parsed.scheme in {"http", "https"} and parsed.netloc:
            safe_url = iri_to_uri(url)
        # Root-relative path
        elif parsed.scheme == "" and url.startswith("/"):
            # Make it absolute (helps for OG tags/prerenderers)
            safe_url = request.build_absolute_uri(url)
        else:
            # Disallow data:, javascript:, relative paths like ../, etc.
            return ""

        safe_url = escape(safe_url)  # defensive: escape quotes/<>&

        return (
            f"background-image:url('{safe_url}');"
            "background-size:cover;"
            "background-attachment:fixed;"
            "background-position:center;"
        )
    except Exception:
        return ""


def _get_sitesettings_cached() -> object | None:
    """
    Fetch SiteSetting singleton with a small cache.
    Returns None if model/table not present or lookup fails.
    """
    if not SiteSetting:
        return None
    cached = cache.get(_CACHE_KEY_SITESettings)
    if cached is not None:
        return cached
    try:
        obj = SiteSetting.objects.first()
    except Exception:
        obj = None
    cache.set(_CACHE_KEY_SITESettings, obj, _CACHE_TIMEOUT)
    return obj


def umis_branding(request) -> dict[str, str]:
    """
    Branding/background context.
    Prefers DB SiteSetting.background_url if available, falling back to settings.
    Emits a *safe* inline style string or empty string.
    """
    bg_url = None

    # From request.site_settings if middleware places it there
    site_settings = getattr(request, "site_settings", None)
    if site_settings and getattr(site_settings, "background_url", None):
        bg_url = site_settings.background_url

    # Else from cached SiteSetting singleton (optional model)
    if not bg_url:
        obj = _get_sitesettings_cached()
        if obj and getattr(obj, "background_url", None):
            bg_url = obj.background_url

    # Else from settings fallback
    if not bg_url:
        bg_url = _get_setting("UMIS_BACKGROUND_IMAGE", None)

    style = _safe_background_style(bg_url, request)

    return {
        "umis_background_style": style,
    }


def global_context(request) -> dict[str, object]:
    """
    Global, safe defaults for templates. Avoids AttributeError if a setting is missing.
    Includes handy flags & values used across the site.
    """
    # Settings with sensible fallbacks
    university_name = _get_setting("UNIVERSITY_NAME", "Clismart University")
    short_name = _get_setting("UNIVERSITY_SHORT_NAME", "Clismart")
    address = _get_setting("UNIVERSITY_ADDRESS", "")
    contact_email = _get_setting("UNIVERSITY_CONTACT_EMAIL", "info@example.edu")
    viewport_width = _get_setting("UMIS_VIEWPORT_WIDTH", "80%")

    # Helpful flags
    is_prod = not bool(_get_setting("DEBUG", True))
    environment = _get_setting("ENVIRONMENT", "development")  # e.g., development/staging/production

    # Canonical URL (None-safe)
    try:
        canonical_url = request.build_absolute_uri()
    except Exception:
        canonical_url = ""

    return {
        "university_name": university_name,
        "university_short_name": short_name,
        "university_address": address,
        "university_contact_email": contact_email,
        "umis_viewport_width": viewport_width,
        "is_production": is_prod,
        "environment": environment,
        "canonical_url": canonical_url,
    }


def latest_news_events(request) -> dict[str, object]:
    """
    Small, cached lists for latest news and upcoming events available on all pages.
    Uses communications.Post and communications.Event if present.
    """
    count_news = int(_get_setting("NEWS_WIDGET_COUNT", 5) or 5)
    count_events = int(_get_setting("EVENT_WIDGET_COUNT", 5) or 5)

    cache_key_news = f"umis:widget:news:{count_news}"
    cache_key_events = f"umis:widget:events:{count_events}"
    news = cache.get(cache_key_news)
    events = cache.get(cache_key_events)

    if news is None:
        try:
            from communications.models import Post  # type: ignore
            news = list(
                Post.objects.filter(is_published=True)
                .only("slug", "title", "published_at")
                .order_by("-published_at")[:count_news]
            )
        except Exception:
            news = []
        cache.set(cache_key_news, news, 60)

    if events is None:
        try:
            from communications.models import Event  # type: ignore
            events = list(
                Event.objects.filter(is_published=True)
                .only("slug", "title", "starts_at")
                .order_by("starts_at")[:count_events]
            )
        except Exception:
            events = []
        cache.set(cache_key_events, events, 60)

    return {
        "latest_news_widget": news,
        "upcoming_events_widget": events,
    }
