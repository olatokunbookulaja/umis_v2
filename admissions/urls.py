from __future__ import annotations

from django.urls import path
from django.views.generic import TemplateView

from admissions.views.apply import submit_application
from admissions.views.html import (
    CycleListView,
    ApplicationStartView,
    ApplicationDetailView,
    ApplicationChoicesView,
    ApplicationUploadView,
    ApplicationEducationView,
    ApplicationRefereesView,
    ApplicationSubmitView,
    PublicLandingView,
    offer_action,
    education_delete,
    referee_delete,
)
from admissions.views import review as staff_review_views
from admissions.views import staff_dashboard as staff_dash


app_name = "admissions"

urlpatterns = [
    # HTML pages
    path("cycles/", CycleListView.as_view(), name="cycle_list"),
    # Back-compat alias for navbar link
    path("cycles/", CycleListView.as_view(), name="cycles"),
    path("apply/<slug:slug>/", ApplicationStartView.as_view(), name="apply_html"),
    path("applications/<str:reference>/", ApplicationDetailView.as_view(), name="application_detail"),
    path("applications/<str:reference>/choices/", ApplicationChoicesView.as_view(), name="application_choices"),
    path("applications/<str:reference>/uploads/", ApplicationUploadView.as_view(), name="application_uploads"),
    path("applications/<str:reference>/submit/", ApplicationSubmitView.as_view(), name="application_submit"),
    path("public/", PublicLandingView.as_view(), name="public_home"),
    path("applications/<str:reference>/education/", ApplicationEducationView.as_view(), name="application_education"),
    path("applications/<str:reference>/referees/", ApplicationRefereesView.as_view(), name="application_referees"),
    path("applications/<str:reference>/education/<int:pk>/delete/", education_delete, name="education_delete"),
    path("applications/<str:reference>/referees/<int:pk>/delete/", referee_delete, name="referee_delete"),
    path("applications/<str:reference>/offer/<str:action>/", offer_action, name="offer_action"),

    # JSON submit endpoint (kept for API use)
    path("apply/", submit_application, name="apply"),

    # Staff review portal
    path("staff/dashboard/", staff_dash.dashboard, name="staff_dashboard"),
    path("staff/reviews/", staff_review_views.review_list, name="review_list"),
    path("staff/reviews/<str:reference>/", staff_review_views.review_detail, name="review_detail"),

    # Simple public info placeholders (wired from navbar); replace with real pages later
    path("requirements/", TemplateView.as_view(template_name="admissions/requirements.html"), name="requirements"),
    path("faqs/", TemplateView.as_view(template_name="admissions/faqs.html"), name="faqs"),
    path("contact/", TemplateView.as_view(template_name="admissions/contact.html"), name="contact"),
]
