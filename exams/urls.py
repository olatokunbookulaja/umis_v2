from __future__ import annotations

from django.urls import path
from exams.views import ExamListView, ExamDetailView

app_name = "exams"

urlpatterns = [
    path("exams/", ExamListView.as_view(), name="exam_list"),
    path("exams/term/<slug:term_slug>/", ExamListView.as_view(), name="exam_list_by_term"),
    path("exams/<int:pk>/", ExamDetailView.as_view(), name="exam_detail"),
]
