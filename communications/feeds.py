from __future__ import annotations

from django.contrib.syndication.views import Feed
from django.utils.feedgenerator import Atom1Feed
from django.urls import reverse

from communications.models import Post, Event


class NewsFeedRSS(Feed):
    title = "News"
    link = "/comms/news/"
    description = "Latest news posts"

    def items(self):
        return Post.objects.filter(is_published=True).order_by("-published_at")[:50]

    def item_title(self, item: Post):
        return item.title

    def item_description(self, item: Post):
        return item.body

    def item_link(self, item: Post):
        return item.get_absolute_url()

    def item_pubdate(self, item: Post):
        return item.published_at


class NewsFeedAtom(NewsFeedRSS):
    feed_type = Atom1Feed
    subtitle = NewsFeedRSS.description


class EventsFeedRSS(Feed):
    title = "Events"
    link = "/comms/events/"
    description = "Upcoming and recent events"

    def items(self):
        return Event.objects.filter(is_published=True).order_by("-starts_at")[:50]

    def item_title(self, item: Event):
        return item.title

    def item_description(self, item: Event):
        return item.description

    def item_link(self, item: Event):
        return item.get_absolute_url()

    def item_pubdate(self, item: Event):
        return item.starts_at


class EventsFeedAtom(EventsFeedRSS):
    feed_type = Atom1Feed
    subtitle = EventsFeedRSS.description

