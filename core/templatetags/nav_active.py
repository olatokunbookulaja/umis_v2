# core/templatetags/nav_active.py
from django import template

register = template.Library()

@register.simple_tag(takes_context=True)
def active_if_namespace(context, namespace: str, request, active_class: str = "active"):
    """
    Returns 'active' if the current resolver namespace matches.
    Usage: {% active_if_namespace 'admissions' request %}
    """
    try:
        rm = request.resolver_match
        if rm and (rm.namespace == namespace or (rm.namespaces and namespace in rm.namespaces)):
            return active_class
    except Exception:
        pass
    return ""

@register.simple_tag(takes_context=True)
def active_if_urlname(context, url_name: str, request, active_class: str = "active"):
    """
    Returns 'active' if the current url_name matches.
    Usage: {% active_if_urlname 'home' request %}
    """
    try:
        rm = request.resolver_match
        if rm and rm.url_name == url_name:
            return active_class
    except Exception:
        pass
    return ""
