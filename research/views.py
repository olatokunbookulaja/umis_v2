from __future__ import annotations

from django.views.generic import ListView, DetailView

from research.models import Project, Publication


class ProjectListView(ListView):
    model = Project
    template_name = "research/project_list.html"
    context_object_name = "projects"
    paginate_by = 24

    def get_queryset(self):
        return Project.objects.select_related("grant").order_by("-starts_on", "title")


class ProjectDetailView(DetailView):
    model = Project
    template_name = "research/project_detail.html"


class PublicationListView(ListView):
    model = Publication
    template_name = "research/publication_list.html"
    context_object_name = "publications"
    paginate_by = 24

    def get_queryset(self):
        return Publication.objects.order_by("-published_on", "title")


class PublicationDetailView(DetailView):
    model = Publication
    template_name = "research/publication_detail.html"
