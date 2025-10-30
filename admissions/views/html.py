from __future__ import annotations

import random
import string

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.generic import ListView, FormView, DetailView, TemplateView

from admissions.forms import (
    ApplicationStartForm,
    ProgramChoicesForm,
    DocumentUploadForm,
    EducationHistoryForm,
    RefereeForm,
)
from admissions.models import (
    AdmissionCycle,
    Application,
    AdmissionOffer,
    ProgramChoice,
    DocumentUpload,
    EducationHistory,
    Referee,
)
from admissions.services.promotion import promote_to_student


def _gen_reference(prefix: str = "APP", length: int = 5) -> str:
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
    return f"{prefix}-{timezone.now().strftime('%Y%m%d')}-{suffix}"


def _unique_reference() -> str:
    for _ in range(8):
        ref = _gen_reference()
        if not Application.objects.filter(reference__iexact=ref).exists():
            return ref
    return ref


class CycleListView(ListView):
    model = AdmissionCycle
    template_name = "admissions/cycle_list.html"
    context_object_name = "cycles"
    paginate_by = 20

    def get_queryset(self):
        return AdmissionCycle.objects.filter(is_active=True).order_by("-opens_on", "title")


class ApplicationStartView(LoginRequiredMixin, FormView):
    form_class = ApplicationStartForm
    template_name = "admissions/application_start.html"

    def dispatch(self, request, *args, **kwargs):
        self.cycle = get_object_or_404(AdmissionCycle, slug=self.kwargs["slug"], is_active=True)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["cycle"] = self.cycle
        return ctx

    def form_valid(self, form):
        ref = _unique_reference()
        app, created = Application.objects.get_or_create(
            user=self.request.user,
            cycle=self.cycle,
            defaults={"reference": ref},
        )
        if created:
            messages.success(self.request, _("Application created: %(ref)s"), {"ref": app.reference})
        else:
            messages.info(self.request, _("You already have an application for this cycle."))
        return redirect("admissions:application_detail", reference=app.reference)


class ApplicationDetailView(LoginRequiredMixin, DetailView):
    model = Application
    template_name = "admissions/application_detail.html"
    context_object_name = "application"
    slug_field = "reference"
    slug_url_kwarg = "reference"

    def get_object(self, queryset=None):
        obj = get_object_or_404(Application, reference__iexact=self.kwargs["reference"], user=self.request.user)
        return obj


@login_required
def offer_action(request: HttpRequest, reference: str, action: str) -> HttpResponse:
    app = get_object_or_404(Application, reference__iexact=reference, user=request.user)
    offer, _ = AdmissionOffer.objects.get_or_create(application=app)
    action = action.lower()
    if action == "accept":
        offer.status = AdmissionOffer.Status.ACCEPTED
        messages.success(request, _("Offer accepted."))
        # Promote to student profile (idempotent)
        try:
            res = promote_to_student(app)
            messages.success(request, _("Promoted to student: %(matric)s"), {"matric": res.matric_number})
        except Exception:
            pass
    elif action == "reject":
        offer.status = AdmissionOffer.Status.REJECTED
        messages.info(request, _("Offer rejected."))
    elif action == "defer":
        offer.status = AdmissionOffer.Status.DEFERRED
        messages.info(request, _("Offer deferred."))
    else:
        raise Http404("Unknown action")
    offer.responded_on = timezone.now()
    offer.save(update_fields=["status", "responded_on"])
    return redirect("admissions:application_detail", reference=app.reference)


class ApplicationChoicesView(LoginRequiredMixin, FormView):
    form_class = ProgramChoicesForm
    template_name = "admissions/application_choices.html"

    def dispatch(self, request, *args, **kwargs):
        self.application = get_object_or_404(Application, reference__iexact=self.kwargs["reference"], user=request.user)
        if self.application.status != Application.Status.DRAFT:
            messages.error(request, _("Application is not editable in its current status."))
            return redirect("admissions:application_detail", reference=self.application.reference)
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()
        existing = {pc.rank: pc.program_id for pc in self.application.choices.all()}
        initial["choice1"] = existing.get(1)
        initial["choice2"] = existing.get(2)
        initial["choice3"] = existing.get(3)
        return initial

    def form_valid(self, form):
        # Upsert three ranks; delete missing
        picks = [form.cleaned_data.get("choice1"), form.cleaned_data.get("choice2"), form.cleaned_data.get("choice3")]
        for idx, program in enumerate(picks, start=1):
            if program:
                obj, _ = ProgramChoice.objects.update_or_create(
                    application=self.application, rank=idx, defaults={"program": program}
                )
            else:
                ProgramChoice.objects.filter(application=self.application, rank=idx).delete()
        messages.success(self.request, _("Program choices updated."))
        return redirect("admissions:application_detail", reference=self.application.reference)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["application"] = self.application
        return ctx


class ApplicationUploadView(LoginRequiredMixin, FormView):
    form_class = DocumentUploadForm
    template_name = "admissions/application_upload.html"

    def dispatch(self, request, *args, **kwargs):
        self.application = get_object_or_404(Application, reference__iexact=self.kwargs["reference"], user=request.user)
        if self.application.status != Application.Status.DRAFT:
            messages.error(request, _("Application is not editable in its current status."))
            return redirect("admissions:application_detail", reference=self.application.reference)
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        # Ensure files handled
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        DocumentUpload.objects.create(
            application=self.application,
            doc_type=form.cleaned_data["doc_type"],
            file=form.cleaned_data["file"],
            notes=form.cleaned_data.get("notes", ""),
        )
        messages.success(self.request, _("Document uploaded."))
        return redirect("admissions:application_detail", reference=self.application.reference)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["application"] = self.application
        ctx["documents"] = self.application.documents.all()
        return ctx


class ApplicationEducationView(LoginRequiredMixin, FormView):
    form_class = EducationHistoryForm
    template_name = "admissions/application_education.html"

    def dispatch(self, request, *args, **kwargs):
        self.application = get_object_or_404(Application, reference__iexact=self.kwargs["reference"], user=request.user)
        if self.application.status != Application.Status.DRAFT:
            messages.error(request, _("Application is not editable in its current status."))
            return redirect("admissions:application_detail", reference=self.application.reference)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        edu = form.save(commit=False)
        edu.application = self.application
        edu.save()
        messages.success(self.request, _("Education history added."))
        return redirect("admissions:application_education", reference=self.application.reference)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["application"] = self.application
        ctx["items"] = self.application.education.all()
        return ctx


class ApplicationRefereesView(LoginRequiredMixin, FormView):
    form_class = RefereeForm
    template_name = "admissions/application_referees.html"

    def dispatch(self, request, *args, **kwargs):
        self.application = get_object_or_404(Application, reference__iexact=self.kwargs["reference"], user=request.user)
        if self.application.status != Application.Status.DRAFT:
            messages.error(request, _("Application is not editable in its current status."))
            return redirect("admissions:application_detail", reference=self.application.reference)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        ref = form.save(commit=False)
        ref.application = self.application
        ref.save()
        messages.success(self.request, _("Referee added."))
        return redirect("admissions:application_referees", reference=self.application.reference)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["application"] = self.application
        ctx["referees"] = self.application.referees.all()
        return ctx


@login_required
def education_delete(request: HttpRequest, reference: str, pk: int) -> HttpResponse:
    app = get_object_or_404(Application, reference__iexact=reference, user=request.user)
    if app.status != Application.Status.DRAFT:
        messages.error(request, _("Application is not editable in its current status."))
        return redirect("admissions:application_detail", reference=app.reference)
    EducationHistory.objects.filter(pk=pk, application=app).delete()
    messages.info(request, _("Education history removed."))
    return redirect("admissions:application_education", reference=app.reference)


@login_required
def referee_delete(request: HttpRequest, reference: str, pk: int) -> HttpResponse:
    app = get_object_or_404(Application, reference__iexact=reference, user=request.user)
    if app.status != Application.Status.DRAFT:
        messages.error(request, _("Application is not editable in its current status."))
        return redirect("admissions:application_detail", reference=app.reference)
    Referee.objects.filter(pk=pk, application=app).delete()
    messages.info(request, _("Referee removed."))
    return redirect("admissions:application_referees", reference=app.reference)


class ApplicationSubmitView(LoginRequiredMixin, DetailView):
    model = Application
    template_name = "admissions/application_submit.html"
    context_object_name = "application"
    slug_field = "reference"
    slug_url_kwarg = "reference"

    def get_object(self, queryset=None):
        return get_object_or_404(Application, reference__iexact=self.kwargs["reference"], user=self.request.user)

    def post(self, request, *args, **kwargs):
        app = self.get_object()
        if app.status != Application.Status.DRAFT:
            messages.info(request, _("Application already submitted or processed."))
            return redirect("admissions:application_detail", reference=app.reference)
        app.status = Application.Status.SUBMITTED
        app.submitted_at = timezone.now()
        app.save(update_fields=["status", "submitted_at", "updated_at"])
        messages.success(request, _("Application submitted."))
        return redirect("admissions:application_detail", reference=app.reference)


class PublicLandingView(TemplateView):
    template_name = "admissions/public_home.html"
