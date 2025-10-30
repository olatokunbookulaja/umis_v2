# core/views/views_org.py
from __future__ import annotations
from django.views.generic import ListView, DetailView
from core.models.org_structure import Faculty, Department, Office, Committee

# Faculties
class FacultyListView(ListView):
    model = Faculty
    template_name = "core/org/faculty_list.html"
    context_object_name = "faculties"
    paginate_by = 48
    def get_queryset(self):
        return Faculty.objects.filter(is_active=True).select_related("institution").order_by("name")

class FacultyDetailView(DetailView):
    model = Faculty
    slug_field = "slug"
    slug_url_kwarg = "slug"
    template_name = "core/org/faculty_detail.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["departments"] = self.object.departments.filter(is_active=True).order_by("name")
        return ctx

# Departments
class DepartmentListView(ListView):
    model = Department
    template_name = "core/org/department_list.html"
    context_object_name = "departments"
    paginate_by = 60
    def get_queryset(self):
        return Department.objects.filter(is_active=True).select_related("faculty").order_by("name")

class DepartmentDetailView(DetailView):
    model = Department
    slug_field = "slug"
    slug_url_kwarg = "slug"
    template_name = "core/org/department_detail.html"

# Offices
class OfficeListView(ListView):
    model = Office
    template_name = "core/org/office_list.html"
    context_object_name = "offices"
    paginate_by = 48
    def get_queryset(self):
        return Office.objects.filter(is_active=True).select_related("institution").order_by("name")

class OfficeDetailView(DetailView):
    model = Office
    slug_field = "slug"
    slug_url_kwarg = "slug"
    template_name = "core/org/office_detail.html"

# Committees
class CommitteeListView(ListView):
    model = Committee
    template_name = "core/org/committee_list.html"
    context_object_name = "committees"
    paginate_by = 48
    def get_queryset(self):
        return Committee.objects.filter(is_active=True).select_related("institution").order_by("name")

class CommitteeDetailView(DetailView):
    model = Committee
    slug_field = "slug"
    slug_url_kwarg = "slug"
    template_name = "core/org/committee_detail.html"
