# core/views/views_geography.py
from __future__ import annotations
from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView
from core.models.geography import State, County, City, Campus

# ----- States -----
class StateListView(ListView):
    model = State
    template_name = "core/geography/state_list.html"
    context_object_name = "states"
    paginate_by = 30

    def get_queryset(self):
        return State.objects.filter(is_active=True).order_by("name")

class StateDetailView(DetailView):
    model = State
    slug_field = "slug"
    slug_url_kwarg = "slug"
    template_name = "core/geography/state_detail.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["counties"] = self.object.counties.filter(is_active=True).order_by("name")
        return ctx

# ----- Counties (scoped under State) -----
class CountyListView(ListView):
    model = County
    template_name = "core/geography/county_list.html"
    context_object_name = "counties"
    paginate_by = 50

    def get_queryset(self):
        self.state = get_object_or_404(State, slug=self.kwargs["state_slug"], is_active=True)
        return (
            County.objects.filter(state=self.state, is_active=True)
            .select_related("state")
            .order_by("name")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["state"] = self.state
        return ctx

class CountyDetailView(DetailView):
    model = County
    template_name = "core/geography/county_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_object(self, queryset=None):
        self.state = get_object_or_404(State, slug=self.kwargs["state_slug"], is_active=True)
        return get_object_or_404(
            County.objects.select_related("state"),
            state=self.state, slug=self.kwargs["slug"], is_active=True
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["state"] = self.state
        ctx["cities"] = self.object.cities.filter(is_active=True).select_related("county", "state").order_by("name")
        return ctx

# ----- Cities (scoped under County) -----
class CityListView(ListView):
    model = City
    template_name = "core/geography/city_list.html"
    context_object_name = "cities"
    paginate_by = 50

    def get_queryset(self):
        self.state = get_object_or_404(State, slug=self.kwargs["state_slug"], is_active=True)
        self.county = get_object_or_404(County, state=self.state, slug=self.kwargs["county_slug"], is_active=True)
        return (
            City.objects.filter(county=self.county, state=self.state, is_active=True)
            .select_related("county", "state")
            .order_by("name")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["state"] = self.state
        ctx["county"] = self.county
        return ctx

class CityDetailView(DetailView):
    model = City
    template_name = "core/geography/city_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_object(self, queryset=None):
        self.state = get_object_or_404(State, slug=self.kwargs["state_slug"], is_active=True)
        self.county = get_object_or_404(County, state=self.state, slug=self.kwargs["county_slug"], is_active=True)
        return get_object_or_404(
            City.objects.select_related("county", "state"),
            county=self.county, state=self.state, slug=self.kwargs["slug"], is_active=True
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["state"] = self.state
        ctx["county"] = self.county
        ctx["campuses"] = self.object.campuses.filter(is_active=True).select_related("city__county__state").order_by("name")
        return ctx

# ----- Campuses (scoped under City) -----
class CampusListView(ListView):
    model = Campus
    template_name = "core/geography/campus_list.html"
    context_object_name = "campuses"
    paginate_by = 50

    def get_queryset(self):
        self.state = get_object_or_404(State, slug=self.kwargs["state_slug"], is_active=True)
        self.county = get_object_or_404(County, state=self.state, slug=self.kwargs["county_slug"], is_active=True)
        self.city = get_object_or_404(City, county=self.county, state=self.state, slug=self.kwargs["city_slug"], is_active=True)
        return Campus.objects.filter(city=self.city, is_active=True).select_related("city__county__state").order_by("name")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["state"] = self.state
        ctx["county"] = self.county
        ctx["city"] = self.city
        return ctx

class CampusDetailView(DetailView):
    model = Campus
    template_name = "core/geography/campus_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_object(self, queryset=None):
        self.state = get_object_or_404(State, slug=self.kwargs["state_slug"], is_active=True)
        self.county = get_object_or_404(County, state=self.state, slug=self.kwargs["county_slug"], is_active=True)
        self.city = get_object_or_404(City, county=self.county, state=self.state, slug=self.kwargs["city_slug"], is_active=True)
        return get_object_or_404(
            Campus.objects.select_related("city__county__state"),
            city=self.city, slug=self.kwargs["slug"], is_active=True
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["state"] = self.state
        ctx["county"] = self.county
        ctx["city"] = self.city
        return ctx
