# core/tests/test_context_processors.py
from core.context_processors import global_context, umis_branding
from django.test import RequestFactory
import types

def test_global_context_defaults(settings):
    settings.configure if hasattr(settings, "configure") else None  # no-op in Django tests
    rf = RequestFactory()
    ctx = global_context(rf.get("/"))
    assert "university_name" in ctx
    assert "canonical_url" in ctx
    assert isinstance(ctx["is_production"], bool)

def test_umis_branding_rejects_js_url():
    rf = RequestFactory()
    req = rf.get("/")
    # Shim request.site_settings
    req.site_settings = types.SimpleNamespace(background_url="javascript:alert(1)")
    ctx = umis_branding(req)
    assert ctx["umis_background_style"] == ""

def test_umis_branding_accepts_https():
    rf = RequestFactory()
    req = rf.get("/")
    req.site_settings = types.SimpleNamespace(background_url="https://example.com/bg.jpg")
    ctx = umis_branding(req)
    assert "background-image:url('https://example.com/bg.jpg')" in ctx["umis_background_style"]

def test_umis_branding_root_relative_absolute():
    rf = RequestFactory()
    req = rf.get("/home")
    req.site_settings = types.SimpleNamespace(background_url="/media/bg.jpg")
    ctx = umis_branding(req)
    assert "http://" in ctx["umis_background_style"] or "https://" in ctx["umis_background_style"]
