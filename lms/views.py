from __future__ import annotations

from django.views.generic import ListView, DetailView

from lms.models import Assignment


class AssignmentListView(ListView):
    model = Assignment
    template_name = "lms/assignment_list.html"
    context_object_name = "assignments"
    paginate_by = 24

    def get_queryset(self):
        qs = Assignment.objects.select_related("course").order_by("-created_at")
        course_slug = self.kwargs.get("course_slug")
        if course_slug:
            try:
                from academics.models import Course  # type: ignore
                c = Course.objects.filter(slug=course_slug).first()
                if c:
                    qs = qs.filter(course=c)
            except Exception:
                qs = qs.filter(course__slug=course_slug)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["course_slug"] = self.kwargs.get("course_slug")
        return ctx


class AssignmentDetailView(DetailView):
    model = Assignment
    template_name = "lms/assignment_detail.html"
