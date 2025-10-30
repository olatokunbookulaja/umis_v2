from __future__ import annotations

from django.urls import path
from service_desk import views

app_name = "service_desk"

urlpatterns = [
    path("request/new/", views.request_create, name="request_create"),
    path("request/thanks/", views.request_thanks, name="request_thanks"),
    path("requests/mine/", views.my_requests, name="my_requests"),
    path("requests/<int:pk>/", views.request_detail, name="request_detail"),
]
