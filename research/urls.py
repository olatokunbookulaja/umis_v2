from __future__ import annotations

from django.urls import path
from research.views import (
    ProjectListView, ProjectDetailView,
    PublicationListView, PublicationDetailView,
)

app_name = "research"

urlpatterns = [
    path("projects/", ProjectListView.as_view(), name="project_list"),
    path("projects/<int:pk>/", ProjectDetailView.as_view(), name="project_detail"),
    path("publications/", PublicationListView.as_view(), name="publication_list"),
    path("publications/<int:pk>/", PublicationDetailView.as_view(), name="publication_detail"),
]
