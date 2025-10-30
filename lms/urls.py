from __future__ import annotations

from django.urls import path
from lms.views import AssignmentListView, AssignmentDetailView

app_name = "lms"

urlpatterns = [
    path("assignments/", AssignmentListView.as_view(), name="assignment_list"),
    path("assignments/course/<slug:course_slug>/", AssignmentListView.as_view(), name="assignment_list_by_course"),
    path("assignments/<int:pk>/", AssignmentDetailView.as_view(), name="assignment_detail"),
]
