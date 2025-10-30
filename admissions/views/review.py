from __future__ import annotations

from django.contrib.admin.views.decorators import staff_member_required
from core.auth.rbac import roles_required
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.utils.translation import gettext as _

from admissions.forms import ApplicationReviewForm
from admissions.models import Application, ApplicationReview


@roles_required("AdmissionsStaff")
@staff_member_required
def review_list(request):
    qs = Application.objects.filter(status__in=[Application.Status.SUBMITTED, Application.Status.UNDER_REVIEW]).order_by("-created_at")
    return render(request, "admissions/review_list.html", {"applications": qs})


@roles_required("AdmissionsStaff")
@staff_member_required
def review_detail(request, reference: str):
    app = get_object_or_404(Application, reference__iexact=reference)
    review, _ = ApplicationReview.objects.get_or_create(application=app)
    if request.method == "POST":
        form = ApplicationReviewForm(request.POST, instance=review)
        if form.is_valid():
            rv = form.save(commit=False)
            rv.reviewed_by = request.user
            rv.save()
            messages.success(request, _("Review updated."))
            return redirect("admissions:review_detail", reference=app.reference)
    else:
        form = ApplicationReviewForm(instance=review)
    return render(request, "admissions/review_detail.html", {"application": app, "form": form, "review": review})
