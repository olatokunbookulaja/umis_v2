from __future__ import annotations

import random
import string
from typing import Optional

from django.http import JsonResponse, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from admissions.models import Application, AdmissionCycle


def _gen_reference(prefix: str = "APP", length: int = 6) -> str:
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
    return f"{prefix}-{timezone.now().strftime('%Y%m%d')}-{suffix}"


def _unique_reference() -> str:
    for _ in range(8):
        ref = _gen_reference()
        if not Application.objects.filter(reference__iexact=ref).exists():
            return ref
    # Return last ref even if race (DB uniqueness saves us)
    return ref


@require_http_methods(["POST"])  # simple JSON endpoint for now
def submit_application(request: HttpRequest) -> HttpResponse:
    if not request.user.is_authenticated:
        return JsonResponse({"error": "auth_required"}, status=401)

    cycle_slug = (request.POST.get("cycle") or request.GET.get("cycle") or "").strip()
    if not cycle_slug:
        return JsonResponse({"error": "missing_cycle"}, status=400)

    cycle = get_object_or_404(AdmissionCycle, slug=cycle_slug, is_active=True)

    ref = (request.POST.get("reference") or "").strip().upper() or _unique_reference()

    app, created = Application.objects.get_or_create(
        user=request.user,
        cycle=cycle,
        reference=ref,
        defaults={"status": Application.Status.DRAFT},
    )

    return JsonResponse(
        {
            "created": bool(created),
            "reference": app.reference,
            "status": app.status,
            "cycle": cycle.slug,
            "url": app.get_absolute_url(),
        }
    )
