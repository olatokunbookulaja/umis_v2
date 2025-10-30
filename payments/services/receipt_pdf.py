from __future__ import annotations

from io import BytesIO
from decimal import Decimal
from typing import Optional

from django.conf import settings

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from reportlab.graphics.barcode import code128, qr
    from reportlab.lib import colors
except Exception:  # pragma: no cover
    A4 = None  # type: ignore
    mm = 1  # type: ignore
    canvas = None  # type: ignore
    code128 = None  # type: ignore
    colors = None  # type: ignore


def render_receipt(invoice) -> bytes:
    if canvas is None:
        # Fallback to simple PDF
        from documents.services.reporting import render_simple_pdf

        return render_simple_pdf(
            title=f"Receipt {invoice.reference}",
            content_lines=[
                f"Receipt for Invoice: {invoice.reference}",
                f"User ID: {invoice.user_id}",
                f"Amount: {invoice.currency} {invoice.amount}",
                f"Status: {invoice.status}",
            ],
        )

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Optional watermark
    wm_path = settings.REPORTLAB_DEFAULTS.get("WATERMARK_PATH") if hasattr(settings, "REPORTLAB_DEFAULTS") else None
    try:
        if wm_path:
            # Center watermark
            wm_w = 120 * mm
            wm_h = 120 * mm
            c.drawImage(str(wm_path), (width - wm_w) / 2, (height - wm_h) / 2, width=wm_w, height=wm_h, preserveAspectRatio=True, mask='auto')
    except Exception:
        pass

    # Header with logo
    y = height - 20 * mm
    logo_path = settings.REPORTLAB_DEFAULTS.get("LOGO_PATH") if hasattr(settings, "REPORTLAB_DEFAULTS") else None
    try:
        if logo_path:
            c.drawImage(str(logo_path), 20 * mm, y - 12 * mm, width=24 * mm, preserveAspectRatio=True, mask='auto')
    except Exception:
        pass

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50 * mm, y, getattr(settings, "INSTITUTION_NAME", "University"))
    y -= 10 * mm
    c.setFont("Helvetica", 11)
    c.drawString(50 * mm, y, f"Receipt for Invoice {invoice.reference}")
    y -= 15 * mm

    # Details box
    c.setFont("Helvetica", 10)
    items = [
        ("Reference", invoice.reference),
        ("User ID", str(invoice.user_id)),
        ("Amount", f"{invoice.currency} {invoice.amount}"),
        ("Status", invoice.status),
    ]
    x_label = 25 * mm
    x_value = 70 * mm
    for label, value in items:
        c.drawString(x_label, y, f"{label}:")
        c.drawString(x_value, y, str(value))
        y -= 7 * mm

    # Barcode + QR code
    try:
        if code128 is not None:
            bc = code128.Code128(invoice.reference, barHeight=15 * mm, barWidth=0.4)
            bc.drawOn(c, 25 * mm, y - 18 * mm)
            y -= 25 * mm
        # QR code for quick verification link
        if qr is not None:
            base = getattr(settings, "SITE_BASE_URL", "")
            verify_url = f"{base.rstrip('/')}/payments/verify/{invoice.reference}/"
            qrobj = qr.QrCodeWidget(verify_url)
            b = qrobj.getBounds()
            size = 30 * mm
            w = b[2] - b[0]
            h = b[3] - b[1]
            # scale to fit
            sx = size / w
            sy = size / h
            from reportlab.graphics.shapes import Drawing
            d = Drawing(size, size)
            d.add(qrobj)
            d.scale(sx, sy)
            render_x = width - 25 * mm - size
            render_y = 25 * mm
            from reportlab.graphics import renderPDF
            renderPDF.draw(d, c, render_x, render_y)
    except Exception:
        pass

    c.setFont("Helvetica-Oblique", 9)
    c.setFillColorRGB(0.3, 0.3, 0.3)
    c.drawString(25 * mm, 15 * mm, "This document is computer generated and valid without signature.")
    c.showPage()
    c.save()
    return buf.getvalue()
