# core/urls_org.py
from __future__ import annotations
from django.urls import path
from core.views.views_org import (
    FacultyListView, FacultyDetailView,
    DepartmentListView, DepartmentDetailView,
    OfficeListView, OfficeDetailView,
    CommitteeListView, CommitteeDetailView,
)

app_name = "core"

urlpatterns = [
    path("faculties/", FacultyListView.as_view(), name="faculty_list"),
    path("faculties/<slug:slug>/", FacultyDetailView.as_view(), name="faculty_detail"),

    path("departments/", DepartmentListView.as_view(), name="department_list"),
    path("departments/<slug:slug>/", DepartmentDetailView.as_view(), name="department_detail"),

    path("offices/", OfficeListView.as_view(), name="office_list"),
    path("offices/<slug:slug>/", OfficeDetailView.as_view(), name="office_detail"),

    path("committees/", CommitteeListView.as_view(), name="committee_list"),
    path("committees/<slug:slug>/", CommitteeDetailView.as_view(), name="committee_detail"),
]
