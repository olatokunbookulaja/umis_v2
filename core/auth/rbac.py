from __future__ import annotations

from functools import wraps
from typing import Iterable

from django.contrib.auth.mixins import UserPassesTestMixin
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse


DEFAULT_ROLE_FIELD = "name"


def user_has_any_role(user, roles: Iterable[str]) -> bool:
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    try:
        return user.groups.filter(name__in=list(roles)).exists()
    except Exception:
        return False


def roles_required(*roles: str, login_url: str | None = None):
    """
    Decorator for FBVs to require membership of any of the given Django groups (roles).
    Superusers bypass this check. Anonymous users are redirected to login.
    """

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            if not request.user.is_authenticated:
                return redirect((login_url or reverse("login")) + f"?next={request.get_full_path()}")
            if user_has_any_role(request.user, roles):
                return view_func(request, *args, **kwargs)
            # Fallback: if user is staff, allow as a convenience (optional)
            if getattr(request.user, "is_staff", False):
                return view_func(request, *args, **kwargs)
            return redirect((login_url or reverse("login")))

        return _wrapped

    return decorator


class RoleRequiredMixin(UserPassesTestMixin):
    required_roles: tuple[str, ...] = tuple()
    raise_exception = False  # redirect by default

    def test_func(self) -> bool:
        user = self.request.user
        return user_has_any_role(user, self.required_roles or ()) or getattr(user, "is_staff", False)

