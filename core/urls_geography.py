# core/urls_geography.py
from __future__ import annotations
from django.urls import path
from core.views.views_geography import (
    StateListView, StateDetailView,
    CountyListView, CountyDetailView,
    CityListView, CityDetailView,
    CampusListView, CampusDetailView,
)

app_name = "core"

urlpatterns = [
    # States
    path("states/", StateListView.as_view(), name="state_list"),
    path("states/<slug:slug>/", StateDetailView.as_view(), name="state_detail"),

    # Counties within a State
    path("states/<slug:state_slug>/counties/", CountyListView.as_view(), name="county_list"),
    path("states/<slug:state_slug>/counties/<slug:slug>/", CountyDetailView.as_view(), name="county_detail"),

    # Cities within a County
    path("states/<slug:state_slug>/counties/<slug:county_slug>/cities/", CityListView.as_view(), name="city_list"),
    path("states/<slug:state_slug>/counties/<slug:county_slug>/cities/<slug:slug>/", CityDetailView.as_view(), name="city_detail"),

    # Campuses within a City
    path(
        "states/<slug:state_slug>/counties/<slug:county_slug>/cities/<slug:city_slug>/campuses/",
        CampusListView.as_view(), name="campus_list"
    ),
    path(
        "states/<slug:state_slug>/counties/<slug:county_slug>/cities/<slug:city_slug>/campuses/<slug:slug>/",
        CampusDetailView.as_view(), name="campus_detail"
    ),
]
