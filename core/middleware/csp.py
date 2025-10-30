from __future__ import annotations

from django.conf import settings


class CSPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if getattr(settings, "USE_CSP", False):
            directives = {
                "default-src": getattr(settings, "CSP_DEFAULT_SRC", "'self'"),
                "script-src": getattr(settings, "CSP_SCRIPT_SRC", "'self'"),
                "style-src": getattr(settings, "CSP_STYLE_SRC", "'self'"),
                "img-src": getattr(settings, "CSP_IMG_SRC", "'self'"),
                "connect-src": getattr(settings, "CSP_CONNECT_SRC", "'self'"),
            }
            policy = "; ".join(f"{k} {v}" for k, v in directives.items() if v)
            response["Content-Security-Policy"] = policy
        return response

