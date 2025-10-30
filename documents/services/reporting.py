from __future__ import annotations

import io
from typing import Mapping

from django.conf import settings

try:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.pdfgen import canvas
except Exception:  # pragma: no cover
    A4 = None  # type: ignore
    landscape = None  # type: ignore
    canvas = None  # type: ignore


def _page_size(name: str):
    if name and name.lower() == "a4":
        return A4
    return A4


def render_simple_pdf(title: str, content_lines: list[str], *, page_size: str | None = None) -> bytes:
    if canvas is None:
        raise RuntimeError("ReportLab is not installed or unavailable")

    buf = io.BytesIO()
    ps = _page_size(page_size or settings.REPORTLAB_DEFAULTS.get("PAGE_SIZE", "A4"))
    c = canvas.Canvas(buf, pagesize=ps)
    c.setTitle(title)
    width, height = ps

    y = height - 50
    c.setFont(settings.REPORTLAB_DEFAULTS.get("FONT_NAME", "Helvetica"), 12)
    c.drawString(50, y, title)
    y -= 30
    for line in content_lines:
        c.drawString(50, y, line[:120])
        y -= 20
        if y < 50:
            c.showPage()
            y = height - 50
    c.showPage()
    c.save()
    return buf.getvalue()

