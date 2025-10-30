# core/utils/search_indexing.py
from __future__ import annotations

from typing import Iterable, Optional

from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from core.models.search import SearchIndex, ModelSpec, _REGISTRY

def _get_spec_for_instance(instance) -> Optional[ModelSpec]:
    key = f"{instance._meta.app_label}.{instance._meta.model_name}"
    return _REGISTRY.get(key)

def update_index_for_instance(instance, *, spec: Optional[ModelSpec] = None) -> SearchIndex:
    """
    Upsert SearchIndex for one object.
    """
    spec = spec or _get_spec_for_instance(instance)
    if not spec:
        raise ValueError("Instance model is not registered for search indexing")

    title = spec.get_title(instance)
    body = ""
    if spec.body_field:
        try:
            body = getattr(instance, spec.body_field) or ""
        except Exception:
            body = ""

    ct = ContentType.objects.get_for_model(instance.__class__)
    idx, _created = SearchIndex.objects.get_or_create(content_type=ct, object_id=instance.pk, defaults={"title": title, "body": body})
    idx.title = title
    idx.body = body
    idx.save(update_fields=["title", "body", "updated_at"])
    return idx

def delete_index_for_instance(instance) -> None:
    ct = ContentType.objects.get_for_model(instance.__class__)
    SearchIndex.objects.filter(content_type=ct, object_id=instance.pk).delete()

def rebuild_index() -> int:
    """
    Rebuild index for all registered models. Returns count indexed.
    """
    total = 0
    with transaction.atomic():
        # For safety, don't purge first in case of runtime errors. You can add a purge step if desired.
        for spec in _REGISTRY.values():
            Model = spec.model
            qs = Model.objects.all()
            for obj in qs.iterator(chunk_size=500):
                try:
                    update_index_for_instance(obj, spec=spec)
                    total += 1
                except Exception:
                    continue
    return total
