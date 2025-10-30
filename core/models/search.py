# core/models/search.py
"""
Production-grade global search engine + optional generic index model.

Highlights
----------
- Global registry: register per-model search behavior (title/body or custom title_func),
  optional perms_func(user-aware filtering), and custom URL attribute.
- PostgreSQL backend: weighted FTS vectors, SearchHeadline() snippets, TrigramSimilarity().
- Graceful fallback: `icontains` search for non-Postgres/dev environments.
- Optional SearchIndex model: generic index row via GFK; useful for admin/tools, not required.

Usage (recommended from each app's AppConfig.ready())
----------------------------------------------------
from django.apps import AppConfig
from core.models.search import register, ModelSpec

class AdmissionsConfig(AppConfig):
    name = "admissions"
    def ready(self):
        from admissions.models import AdmissionCycle, Application
        register(ModelSpec(model=AdmissionCycle, title_field="title", body_field="description"))
        register(ModelSpec(model=Application, title_field="reference"))

Quick start (anywhere)
----------------------
from core.models.search import search
results = search("engineering scholarships", limit=30, user=request.user)

Notes
-----
- For best results on Postgres, enable pg_trgm and GIN indexes via migrations.
- Keep registrations light to avoid circular imports; do them in apps.py ready().
- This module intentionally avoids importing your app models at import-time.
"""
from __future__ import annotations
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from django.db import connection, models
from django.db.models import F, Model, Q, QuerySet
from django.urls import reverse
from django.utils.translation import get_language
from django.contrib.contenttypes.fields import GenericForeignKey

# Move model imports for try_register_defaults to top for PEP8 compliance
try:
    from core.models.institution import Institution
except ImportError:
    Institution = None
try:
    from core.models.geography import Campus, City, County, State
except ImportError:
    Campus = City = County = State = None
try:
    from core.models.org_structure import Committee, Department, Faculty, Office
except ImportError:
    Committee = Department = Faculty = Office = None
try:
    from communications.models import Event, Post
except ImportError:
    Event = Post = None
try:
    from admissions.models import AdmissionCycle, Application
except ImportError:
    AdmissionCycle = Application = None
try:
    from academics.models import Course, Program
except ImportError:
    Course = Program = None
try:
    from people.models import AlumniProfile, StaffProfile, StudentProfile
except ImportError:
    AlumniProfile = StaffProfile = StudentProfile = None

# -----------------------------------------------------------------------------
# Optional Postgres imports (guarded) -----------------------------------------
_PG_IMPORT_OK = False
try:  # pragma: no cover - import guard
    from django.contrib.postgres.indexes import GinIndex
    from django.contrib.postgres.search import (
        SearchHeadline,
        SearchQuery,
        SearchRank,
        SearchVector,
        SearchVectorField,
        TrigramSimilarity,
    )
    _PG_IMPORT_OK = True
except Exception:  # pragma: no cover
    # Fallback types so the app can run on SQLite/etc. without contrib.postgres.
    class SearchVectorField(models.TextField):
        description = "Fallback TextField (SearchVectorField unavailable)"

    class GinIndex(models.Index):
        pass

    class SearchQuery:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("PostgreSQL search is not available")
        def __or__(self, other):
            return self

    class SearchRank:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("PostgreSQL search is not available")
        def __add__(self, other):
            return self

    class SearchVector:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("PostgreSQL search is not available")
        def __add__(self, other):
            return self

    class SearchHeadline:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("PostgreSQL search is not available")

    class TrigramSimilarity:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("PostgreSQL search is not available")

# -----------------------------------------------------------------------------
# Optional generic SearchIndex model ------------------------------------------
# -----------------------------------------------------------------------------
class SearchIndex(models.Model):
    """
    Generic search index row referencing any object via GFK.
    This is optional (search() works directly on models via the registry),
    but is handy for admin rebuilds and ad-hoc cross-app indexing.
    """

    content_type = models.ForeignKey(
        "contenttypes.ContentType", on_delete=models.CASCADE
    )
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")  # type: ignore

    title = models.CharField(max_length=255)
    body = models.TextField(blank=True)
    search_vector = SearchVectorField(
        null=True, blank=True
    )  # only effective on Postgres

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Search Index"
        verbose_name_plural = "Search Indexes"
        indexes = [
            GinIndex(fields=["search_vector"]),  # Postgres FTS index (no-op elsewhere)
            models.Index(fields=["title"]),
            models.Index(fields=["content_type", "object_id"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["content_type", "object_id"], name="uniq_searchindex_ct_obj"
            ),
        ]

    def __str__(self) -> str:  # pragma: no cover
        ct_id = getattr(self, "content_type_id", None)
        return f"{self.title} [{ct_id}:{self.object_id}]"

    def get_absolute_url(self) -> str:
        """
        Delegate to related object's get_absolute_url if it exists; otherwise
        use a generic detail route (ensure you have core:search_index_detail if you rely on it).
        """
        try:
            if self.content_object and hasattr(self.content_object, "get_absolute_url"):
                url = self.content_object.get_absolute_url()
                if isinstance(url, str):
                    return url
        except Exception:
            pass
        return reverse("core:search_index_detail", args=[str(self.pk)])


# -----------------------------------------------------------------------------
# Public result type -----------------------------------------------------------
# -----------------------------------------------------------------------------
@dataclass
class SearchResult:
    model: str
    pk: int
    title: str
    url: str
    snippet: str | None = None
    rank: float | None = None


# -----------------------------------------------------------------------------
# Registry (per-model registration) -------------------------------------------
# -----------------------------------------------------------------------------
class TitleFunc(Protocol):
    def __call__(self, obj: Any) -> str: ...


class PermsFunc(Protocol):
    def __call__(self, obj: Any, user: Any) -> bool: ...


@dataclass
class ModelSpec:
    """
    Configuration for including a model in global search.

    Provide either (title_field[, body_field]) or a custom title_func.
    Optionally provide perms_func(obj, user) to filter results per viewer.
    url_attr lets you override where to fetch the URL from (defaults to get_absolute_url).
    """

    model: type[Model]
    title_field: str | None = None
    body_field: str | None = None
    title_func: TitleFunc | None = None
    perms_func: PermsFunc | None = None
    url_attr: str = "get_absolute_url"  # callable or property on the instance

    def get_title(self, obj: Any) -> str:
        if self.title_func:
            try:
                return str(self.title_func(obj))
            except Exception:
                return str(obj)
        if self.title_field:
            try:
                return str(getattr(obj, self.title_field))
            except Exception:
                return str(obj)
        return str(obj)

    def can_view(self, obj: Any, user: Any) -> bool:
        if self.perms_func:
            try:
                return bool(self.perms_func(obj, user))
            except Exception:
                return False
        return True


_REGISTRY: dict[str, ModelSpec] = {}


def register(spec: ModelSpec) -> None:
    """
    Register a model for participation in global search.

    Call this from each app's AppConfig.ready() to avoid circular imports:
        register(ModelSpec(model=MyModel, title_field="name", body_field="description"))
    """
    key = f"{spec.model._meta.app_label}.{spec.model._meta.model_name}"
    _REGISTRY[key] = spec


def _all_specs() -> Sequence[ModelSpec]:
    return list(_REGISTRY.values())


# -----------------------------------------------------------------------------
# Backend selection helpers ----------------------------------------------------
# -----------------------------------------------------------------------------
_LANG_TO_TS_CONFIG = {
    "en": "english",
    "fr": "french",
    # extend as needed
}

_PG_READY: bool | None = None


def _pg_ready() -> bool:
    """
    Is the DB PostgreSQL and django.contrib.postgres imports succeeded?
    Result is cached per-process in _PG_READY.
    """
    global _PG_READY
    if _PG_READY is not None:
        return _PG_READY
    if not _PG_IMPORT_OK:
        _PG_READY = False
        return _PG_READY
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
        _PG_READY = connection.vendor == "postgresql"
    except Exception:
        _PG_READY = False
    return bool(_PG_READY)


# -----------------------------------------------------------------------------
# PostgreSQL backend: weighted vector + headline + trigram ---------------------
# -----------------------------------------------------------------------------
def _pg_headline_expr(field: str, sq: SearchQuery):
    return SearchHeadline(
        field,
        sq,
        start_sel="<mark>",
        stop_sel="</mark>",
        short_word=3,
        min_words=10,
        max_words=28,
        highlight_all=False,
    )


def _pg_vector_for_spec(spec: ModelSpec, config: str) -> SearchVector:
    """
    Build a weighted SearchVector for the spec. Unconfigured models fall back to 'id'.
    """
    weights = {
        "name": "A",
        "title": "A",
        "slug": "B",
        "code": "B",
        "summary": "C",
        "description": "C",
        "about_html": "C",
        "address": "C",
    }
    vec = None
    if spec.title_field:
        v = SearchVector(
            spec.title_field, weight=weights.get(spec.title_field, "A"), config=config
        )
        vec = v if vec is None else (vec + v)
    if spec.body_field:
        v = SearchVector(
            spec.body_field, weight=weights.get(spec.body_field, "C"), config=config
        )
        vec = v if vec is None else (vec + v)
    if vec is None:  # no configured fields (rare; keep harmless)
        vec = SearchVector("id", config=config)
    return vec


def _postgres_search(
    specs: Sequence[ModelSpec], query: str, limit: int, user
) -> list[SearchResult]:
    if not query or not query.strip():
        return []
    q = query.strip()

    lang = (get_language() or "en")[:2]
    ts_cfg = _LANG_TO_TS_CONFIG.get(lang, "english")

    # Combine plain + prefix/raw variants (good balance of precision/recall)
    sq = SearchQuery(q, search_type="plain", config=ts_cfg) | SearchQuery(
        f"{q}:*", search_type="raw", config=ts_cfg
    )

    results: list[SearchResult] = []

    for spec in specs:
        ModelCls = spec.model
        vec = _pg_vector_for_spec(spec, ts_cfg)

        # Rank on FTS match; broaden with icontains on title_field for partials
        if spec.title_field:
            base = ModelCls.objects.alias(
                search_vector=vec, rank=SearchRank(vec, sq)
            ).filter(Q(search_vector=sq) | Q(**{f"{spec.title_field}__icontains": q}))
        else:
            base = ModelCls.objects.alias(
                search_vector=vec, rank=SearchRank(vec, sq)
            ).filter(search_vector=sq)

        # Optional trigram boost (title similarity); tolerate missing extension
        try:
            if spec.title_field:
                base = base.alias(sim=TrigramSimilarity(spec.title_field, q)).order_by(
                    F("rank").desc(nulls_last=True),
                    F("sim").desc(nulls_last=True),
                )
            else:
                base = base.order_by(F("rank").desc(nulls_last=True))
        except Exception:
            base = base.order_by(F("rank").desc(nulls_last=True))

        # Headline snippets from body if available
        qs: QuerySet = base
        if spec.body_field:
            qs = qs.annotate(_snippet=_pg_headline_expr(spec.body_field, sq))

        for obj in qs[:limit]:
            if not spec.can_view(obj, user):
                continue

            # Title
            title = spec.get_title(obj)

            # URL: support callable or attribute, robust fallbacks
            url = "#"
            if hasattr(obj, spec.url_attr):
                try:
                    attr = getattr(obj, spec.url_attr)
                    url = str(attr() if callable(attr) else attr)
                except Exception:
                    url = "#"

            results.append(
                SearchResult(
                    model=ModelCls.__name__,
                    pk=obj.pk,
                    title=title,
                    url=str(url),
                    snippet=getattr(obj, "_snippet", None),
                    rank=getattr(obj, "rank", None),
                )
            )

    # De-duplicate on (model, pk) and sort by rank desc
    seen: set[tuple[str, int]] = set()
    deduped: list[SearchResult] = []
    for r in sorted(results, key=lambda x: (x.rank or 0.0), reverse=True):
        key = (r.model, r.pk)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(r)
    return deduped[:limit]


# -----------------------------------------------------------------------------
# Simple fallback backend: icontains on title/body -----------------------------
# -----------------------------------------------------------------------------
def _simple_search(
    specs: Sequence[ModelSpec], query: str, limit: int, user
) -> list[SearchResult]:
    if not query or not query.strip():
        return []
    q = query.strip()

    results: list[SearchResult] = []

    for spec in specs:
        ModelCls = spec.model

        filters = Q()
        added = False
        if spec.title_field:
            filters |= Q(**{f"{spec.title_field}__icontains": q})
            added = True
        if spec.body_field:
            filters |= Q(**{f"{spec.body_field}__icontains": q})
            added = True
        if not added:
            # Skip unconfigured models in fallback mode; otherwise we'd match all rows
            continue

        for obj in ModelCls.objects.filter(filters)[:limit]:
            if not spec.can_view(obj, user):
                continue

            title = spec.get_title(obj)

            url = "#"
            if hasattr(obj, spec.url_attr):
                try:
                    attr = getattr(obj, spec.url_attr)
                    url = attr() if callable(attr) else str(attr)
                except Exception:
                    url = "#"

            snippet: str | None = None
            if spec.body_field:
                try:
                    body = getattr(obj, spec.body_field)
                    if body:
                        snippet = str(body)[:220]
                except Exception:
                    snippet = None

            results.append(
                SearchResult(
                    model=ModelCls.__name__,
                    pk=obj.pk,
                    title=title,
                    url=str(url),
                    snippet=snippet,
                )
            )

    return results[:limit]


# -----------------------------------------------------------------------------
# Public API ------------------------------------------------------------------
# -----------------------------------------------------------------------------
def search(query: str, *, limit: int = 24, user=None) -> list[SearchResult]:
    """
    Global search across all registered ModelSpecs.

    - On PostgreSQL: FTS (weighted vectors + rank) + trigram title boost + headline snippets.
    - Else: falls back to icontains on configured fields.
    - Results are permission-filtered via optional perms_func.
    """
    specs = _all_specs()
    if not specs:
        return []
    if _pg_ready():
        try:
            return _postgres_search(specs, query, limit, user)
        except Exception:
            # If FTS fails at runtime (e.g., missing extension), fall back safely
            return _simple_search(specs, query, limit, user)
    return _simple_search(specs, query, limit, user)


# -----------------------------------------------------------------------------
# Optional: light default registrations (guarded) ------------------------------
# Keep this minimal; prefer explicit registration in apps.py to avoid imports.
# -----------------------------------------------------------------------------
def try_register_defaults() -> None:
    """
    Attempt a few common registrations if imports succeed.
    Adjust to match your project's actual apps/models/field names.
    """
    # Core
    try:
        from core.models.institution import Institution

        register(
            ModelSpec(model=Institution, title_field="name", body_field="about_html")
        )
    except Exception:
        pass

    try:
        from core.models.geography import Campus, City, County, State

        register(ModelSpec(model=State, title_field="name"))
        register(ModelSpec(model=County, title_field="name"))
        register(ModelSpec(model=City, title_field="name"))
        register(ModelSpec(model=Campus, title_field="name", body_field="address"))
    except Exception:
        pass

    try:
        from core.models.org_structure import Committee, Department, Faculty, Office

        register(ModelSpec(model=Faculty, title_field="name"))
        register(ModelSpec(model=Department, title_field="name"))
        register(ModelSpec(model=Office, title_field="name"))
        register(ModelSpec(model=Committee, title_field="name"))
    except Exception:
        pass

    # Communications
    try:
        from communications.models import Event, Post  # type: ignore

        register(ModelSpec(model=Post, title_field="title", body_field="body"))
        register(ModelSpec(model=Event, title_field="title", body_field="description"))
    except Exception:
        pass

    # Admissions
    try:
        from admissions.models import AdmissionCycle, Application  # type: ignore

        register(
            ModelSpec(
                model=AdmissionCycle, title_field="title", body_field="description"
            )
        )
        register(ModelSpec(model=Application, title_field="reference"))
    except Exception:
        pass

    # Academics
    try:
        from academics.models import Course, Program  # type: ignore

        register(ModelSpec(model=Program, title_field="name", body_field="description"))
        register(ModelSpec(model=Course, title_field="title", body_field="outline"))
    except Exception:
        pass

    # People
    if StudentProfile:
        register(ModelSpec(model=StudentProfile, title_field="full_name"))
    if StaffProfile:
        register(ModelSpec(model=StaffProfile, title_field="full_name"))
    if AlumniProfile:
        register(ModelSpec(model=AlumniProfile, title_field="full_name"))


__all__ = [
    "SearchIndex",
    "SearchResult",
    "ModelSpec",
    "register",
    "search",
    "try_register_defaults",
]
