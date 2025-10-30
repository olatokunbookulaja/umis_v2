# core/urls_search.py
from __future__ import annotations
from django.urls import path
from core.views.views_search import search, search_suggest, SearchIndexDetailView

app_name = "core"

urlpatterns = [
    path("search/", search, name="search"),
    path("search/suggest/", search_suggest, name="search_suggest"),
    path("search/index/<int:pk>/", SearchIndexDetailView.as_view(), name="search_index_detail"),
]
