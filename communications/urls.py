from __future__ import annotations

from django.urls import path
from communications.views import (
    PostDetailView,
    EventDetailView,
    PostListView,
    EventListView,
)
from communications.feeds import (
    NewsFeedRSS,
    NewsFeedAtom,
    EventsFeedRSS,
    EventsFeedAtom,
)

app_name = "communications"

urlpatterns = [
    # Lists
    path("news/", PostListView.as_view(), name="post_list"),
    path("events/", EventListView.as_view(), name="event_list"),

    path("news/<slug:slug>/", PostDetailView.as_view(), name="post_detail"),
    path("events/<slug:slug>/", EventDetailView.as_view(), name="event_detail"),

    # Feeds
    path("feeds/news.rss", NewsFeedRSS(), name="news_feed_rss"),
    path("feeds/news.atom", NewsFeedAtom(), name="news_feed_atom"),
    path("feeds/events.rss", EventsFeedRSS(), name="events_feed_rss"),
    path("feeds/events.atom", EventsFeedAtom(), name="events_feed_atom"),
]
