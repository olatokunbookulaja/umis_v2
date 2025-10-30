from __future__ import annotations

from django.views.generic import ListView, DetailView

from exams.models import Exam


class ExamListView(ListView):
    model = Exam
    template_name = "exams/exam_list.html"
    context_object_name = "exams"
    paginate_by = 24

    def get_queryset(self):
        qs = Exam.objects.select_related("course", "term").order_by("starts_at")
        term_slug = self.kwargs.get("term_slug")
        if term_slug:
            try:
                from academics.models import Term  # type: ignore
                t = Term.objects.filter(slug=term_slug).first()
                if t:
                    qs = qs.filter(term=t)
            except Exception:
                qs = qs.filter(term__slug=term_slug)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["term_slug"] = self.kwargs.get("term_slug")
        return ctx


class ExamDetailView(DetailView):
    model = Exam
    template_name = "exams/exam_detail.html"
