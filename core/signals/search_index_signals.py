# core/signals/search_index_signals.py
from __future__ import annotations

from typing import Optional, Callable

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from core.models.search import SearchIndex, ModelSpec, _REGISTRY

# -----------------------------------------------------------------------------
# Optional external helpers (graceful fallback if not available)
# -----------------------------------------------------------------------------
try:
    from core.utils.search_indexing import (  # type: ignore
        update_index_for_instance as _ext_update_index_for_instance,
        delete_index_for_instance as _ext_delete_index_for_instance,
    )
except Exception:
    _ext_update_index_for_instance = None
    _ext_delete_index_for_instance = None


# -----------------------------------------------------------------------------
# Settings toggle
# -----------------------------------------------------------------------------
SEARCH_INDEXING_ENABLED: bool = getattr(settings, "SEARCH_INDEXING_ENABLED", True)


# -----------------------------------------------------------------------------
# Local safe fallbacks (used if utils are not available)
# -----------------------------------------------------------------------------
def _fallback_update_index_for_instance(instance, spec: Optional[ModelSpec] = None) -> SearchIndex:
    """
    Minimal, safe index updater:
    - Title = spec.title_field or common name/title, else str(instance)
    - Body  = spec.body_field or common description fields
    """
    ct = ContentType.objects.get_for_model(instance, for_concrete_model=False)

    title: str
    if spec and spec.title_field:
        title = getattr(instance, spec.title_field, None) or str(instance)
    else:
        title = (
            getattr(instance, "title", None)
            or getattr(instance, "name", None)
            or getattr(instance, "full_name", None)
            or str(instance)
        )

    body = ""
    if spec and spec.body_field:
        body = getattr(instance, spec.body_field, "") or ""
    else:
        body = (
            getattr(instance, "description", None)
            or getattr(instance, "about_html", None)
            or getattr(instance, "bio", None)
            or ""
        )

    obj, _created = SearchIndex.objects.update_or_create(
        content_type=ct,
        object_id=instance.pk,
        defaults={"title": str(title), "body": str(body)},
    )
    return obj


def _fallback_delete_index_for_instance(instance) -> None:
    ct = ContentType.objects.get_for_model(instance, for_concrete_model=False)
    SearchIndex.objects.filter(content_type=ct, object_id=instance.pk).delete()


# Decide which implementation to call
_update_index_for_instance: Callable = (
    _ext_update_index_for_instance or _fallback_update_index_for_instance
)
_delete_index_for_instance: Callable = (
    _ext_delete_index_for_instance or _fallback_delete_index_for_instance
)


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def _is_registered_instance(instance) -> Optional[ModelSpec]:
    """
    Return ModelSpec for this instance if the model is registered for global search.
    """
    key = f"{instance._meta.app_label}.{instance._meta.model_name}"
    return _REGISTRY.get(key)


def _should_ignore_signal(sender, instance, **kwargs) -> bool:
    """
    Centralized guard for noisy/unsafe contexts.
    """
    if not SEARCH_INDEXING_ENABLED:
        return True

    # Never index SearchIndex rows themselves
    if isinstance(instance, SearchIndex):
        return True

    # Skip fixtures / raw saves
    if kwargs.get("raw"):
        return True

    # Skip bulk operations (post_save doesn't fire for bulk_create anyway, but just in case)
    if kwargs.get("using") is None:
        # very defensive: some third-party signals pass odd kwargs
        pass

    return False


# -----------------------------------------------------------------------------
# Receivers
# -----------------------------------------------------------------------------
@receiver(
    post_save,
    dispatch_uid="core.search_index.post_save.any_model",
)
def _search_index_on_save(sender, instance, created, **kwargs):
    """
    After a model instance is saved, schedule an index update.
    - Only for models registered in the global search registry.
    - Runs in transaction.on_commit to avoid indexing rolled-back rows.
    """
    if _should_ignore_signal(sender, instance, **kwargs):
        return

    spec = _is_registered_instance(instance)
    if not spec:
        return

    # Respect perms_func indirectly: indexing doesn't expose data itself,
    # the search() filtering happens at query-time. Index whole record safely.

    def _do_update():
        try:
            _update_index_for_instance(instance, spec=spec)
        except Exception:
            # Fail quietly; you can rebuild via management command or admin action.
            # Consider logging if you want observability:
            # logger.exception("SearchIndex update failed for %s pk=%s", sender, instance.pk)
            pass

    # Ensure the row exists in DB before indexing
    try:
        transaction.on_commit(_do_update)
    except Exception:
        # If we're out of a transaction, run immediately
        _do_update()


@receiver(
    post_delete,
    dispatch_uid="core.search_index.post_delete.any_model",
)
def _search_index_on_delete(sender, instance, **kwargs):
    """
    When a model instance is deleted, remove its index row if present.
    """
    if _should_ignore_signal(sender, instance, **kwargs):
        return

    spec = _is_registered_instance(instance)
    if not spec:
        return

    try:
        _delete_index_for_instance(instance)
    except Exception:
        # Swallow errors to avoid cascading delete issues
        pass
