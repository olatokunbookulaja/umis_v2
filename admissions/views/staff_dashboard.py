from __future__ import annotations

from datetime import date, timedelta

from django.contrib.admin.views.decorators import staff_member_required
from core.auth.rbac import roles_required
from django.db.models import Count
from django.shortcuts import render

from admissions.models import Application


@roles_required("AdmissionsStaff")
@staff_member_required
def dashboard(request):
    today = date.today()
    qs = Application.objects.all()
    by_status = qs.values("status").annotate(c=Count("id")).order_by()
    today_new = qs.filter(created_at__date=today).count()
    today_updated = qs.filter(updated_at__date=today).count()

    # 14-day trends for created and updated
    days = [today - timedelta(days=i) for i in range(13, -1, -1)]
    trend_created = []
    trend_updated = []
    for d in days:
        trend_created.append(qs.filter(created_at__date=d).count())
        trend_updated.append(qs.filter(updated_at__date=d).count())
    max_created = max(trend_created) if trend_created else 1
    max_updated = max(trend_updated) if trend_updated else 1
    # Recent activity (last 10 updates)
    recent = (
        qs.select_related("user", "cycle")
        .order_by("-updated_at")[:10]
    )

    ctx = {
        "by_status": list(by_status),
        "today_new": today_new,
        "today_updated": today_updated,
        "trend_days": [d.strftime("%m-%d") for d in days],
        "trend_created": trend_created,
        "trend_updated": trend_updated,
        "max_created": max_created or 1,
        "max_updated": max_updated or 1,
        "recent": recent,
    }

    # Latest news/events for quick visibility
    latest_news = []
    upcoming_events = []
    try:
        from communications.models import Post, Event  # type: ignore
        latest_news = list(Post.objects.filter(is_published=True).order_by("-published_at")[:5])
        upcoming_events = list(Event.objects.filter(is_published=True).order_by("starts_at")[:5])
    except Exception:
        pass
    ctx.update({
        "latest_news": latest_news,
        "upcoming_events": upcoming_events,
    })
    return render(request, "admissions/staff_dashboard.html", ctx)
