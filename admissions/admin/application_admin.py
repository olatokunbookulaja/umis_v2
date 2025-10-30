from __future__ import annotations

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from admissions.models import (
    AdmissionCycle,
    Application,
    ProgramChoice,
    AdmissionOffer,
    DocumentUpload,
    Referee,
    EducationHistory,
    ApplicationReview,
)


class ChecklistReadyFilter(admin.SimpleListFilter):
    title = _("Checklist")
    parameter_name = "checklist"

    def lookups(self, request, model_admin):
        return (
            ("ready", _("Ready")),
            ("needs_docs", _("Needs docs")),
            ("no_review", _("No review")),
        )

    def queryset(self, request, queryset):
        val = self.value()
        if val == "no_review":
            return queryset.filter(review__isnull=True)
        if val == "ready":
            return queryset.filter(
                review__is_complete=True, review__has_required_docs=True, review__is_eligible=True
            )
        if val == "needs_docs":
            return queryset.exclude(
                review__is_complete=True, review__has_required_docs=True, review__is_eligible=True
            )
        return queryset


@admin.register(AdmissionCycle)
class AdmissionCycleAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "opens_on", "closes_on", "is_active")
    list_display_links = ("title",)
    list_filter = ("status", "is_active")
    search_fields = ("title",)
    fieldsets = (
        (None, {"fields": ("title", ("status", "is_active"))}),
        ("Schedule", {"fields": ("opens_on", "closes_on"), "classes": ("collapse",)}),
        ("Body", {"fields": ("description",), "classes": ("collapse",)}),
    )


class ProgramChoiceInline(admin.TabularInline):
    model = ProgramChoice
    extra = 0
    classes = ("collapse",)
    show_change_link = True


class DocumentUploadInline(admin.TabularInline):
    model = DocumentUpload
    extra = 0
    classes = ("collapse",)
    show_change_link = True


class RefereeInline(admin.TabularInline):
    model = Referee
    extra = 0
    classes = ("collapse",)
    show_change_link = True


class ApplicationReviewInline(admin.StackedInline):
    model = ApplicationReview
    extra = 0
    max_num = 1
    can_delete = False
    show_change_link = True
    classes = ("collapse",)


class EducationHistoryInline(admin.TabularInline):
    model = EducationHistory
    extra = 0
    classes = ("collapse",)
    show_change_link = True


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("reference", "user", "cycle", "status", "checklist_ready", "created_at")
    list_display_links = ("reference",)
    list_filter = ("status", "cycle", ChecklistReadyFilter, ("submitted_at", admin.DateFieldListFilter))
    search_fields = ("reference", "user__username", "user__email")
    readonly_fields = ("created_at", "updated_at")
    inlines = [ProgramChoiceInline, DocumentUploadInline, RefereeInline, EducationHistoryInline, ApplicationReviewInline]
    date_hierarchy = "created_at"
    list_select_related = ("cycle", "user")
    fieldsets = (
        (None, {
            "fields": (("reference", "status"), ("user", "cycle")),
        }),
        (_("Timestamps"), {
            "fields": (("created_at", "updated_at"),),
            "classes": ("collapse",),
        }),
    )
    actions = (
        "action_create_review",
        "action_mark_under_review",
        "action_offer_admission",
        "action_reject_admission",
        "action_transition_by_checklist",
        "action_mark_checklist_ready",
        "action_mark_checklist_needs_docs",
        "action_accept_and_promote",
        "action_offer_and_notify",
    )

    @admin.display(boolean=True, description=_("Checklist ready"))
    def checklist_ready(self, obj: Application) -> bool:
        rv = getattr(obj, "review", None)
        return bool(rv and rv.is_complete and rv.has_required_docs and rv.is_eligible)

    @admin.action(description="Create review rows for selected applications")
    def action_create_review(self, request, queryset):
        created = 0
        for app in queryset:
            try:
                ApplicationReview.objects.get_or_create(application=app)
                created += 1
            except Exception:
                continue
        self.message_user(request, f"Ensured review for {created} application(s)")

    @admin.action(description="Mark selected as UNDER_REVIEW")
    def action_mark_under_review(self, request, queryset):
        updated = queryset.update(status=Application.Status.UNDER_REVIEW)
        self.message_user(request, f"Updated {updated} application(s)")

    @admin.action(description="Offer admission for selected")
    def action_offer_admission(self, request, queryset):
        count = 0
        for app in queryset:
            try:
                app.status = Application.Status.OFFERED
                app.save(update_fields=["status", "updated_at"])
                AdmissionOffer.objects.get_or_create(application=app)
                count += 1
            except Exception:
                continue
        self.message_user(request, f"Offered {count} application(s)")

    @admin.action(description="Reject admission for selected")
    def action_reject_admission(self, request, queryset):
        updated = queryset.update(status=Application.Status.REJECTED)
        self.message_user(request, f"Rejected {updated} application(s)")

    @admin.action(description="Transition by checklist (Review → UNDER_REVIEW/OFFERED)")
    def action_transition_by_checklist(self, request, queryset):
        moved_offered = 0
        moved_review = 0
        for app in queryset:
            try:
                rv = getattr(app, "review", None)
                if rv and rv.is_complete and rv.has_required_docs and rv.is_eligible:
                    app.status = Application.Status.OFFERED
                    app.save(update_fields=["status", "updated_at"])
                    AdmissionOffer.objects.get_or_create(application=app)
                    moved_offered += 1
                else:
                    if app.status == Application.Status.SUBMITTED:
                        app.status = Application.Status.UNDER_REVIEW
                        app.save(update_fields=["status", "updated_at"])
                        moved_review += 1
            except Exception:
                continue
        self.message_user(
            request,
            f"Moved {moved_review} to UNDER_REVIEW, {moved_offered} to OFFERED",
        )

    @admin.action(description="Mark checklist READY for selected (create review if needed)")
    def action_mark_checklist_ready(self, request, queryset):
        count = 0
        for app in queryset:
            try:
                rv, _ = ApplicationReview.objects.get_or_create(application=app)
                rv.is_complete = True
                rv.has_required_docs = True
                rv.is_eligible = True
                rv.save(update_fields=["is_complete", "has_required_docs", "is_eligible", "updated_at"])
                count += 1
            except Exception:
                continue
        self.message_user(request, f"Checklist set READY for {count} application(s)")

    @admin.action(description="Mark checklist as NEEDS DOCS for selected")
    def action_mark_checklist_needs_docs(self, request, queryset):
        count = 0
        for app in queryset:
            try:
                rv, _ = ApplicationReview.objects.get_or_create(application=app)
                rv.has_required_docs = False
                rv.save(update_fields=["has_required_docs", "updated_at"])
                count += 1
            except Exception:
                continue
        self.message_user(request, f"Checklist set NEEDS DOCS for {count} application(s)")

    @admin.action(description="Accept offer and promote to student (bulk)")
    def action_accept_and_promote(self, request, queryset):
        from django.utils import timezone
        from admissions.models import AdmissionOffer
        from admissions.services.promotion import promote_to_student

        accepted = 0
        promoted = 0
        for app in queryset:
            try:
                # Ensure offer exists, mark accepted
                offer, _ = AdmissionOffer.objects.get_or_create(application=app)
                offer.status = AdmissionOffer.Status.ACCEPTED
                offer.responded_on = timezone.now()
                offer.save(update_fields=["status", "responded_on", "updated_at"])
                app.status = Application.Status.ACCEPTED
                app.save(update_fields=["status", "updated_at"])
                accepted += 1

                res = promote_to_student(app)
                if res.created:
                    promoted += 1
            except Exception:
                continue
        self.message_user(request, f"Accepted {accepted} and promoted {promoted} student(s)")

    @admin.action(description="Offer admission and email applicant (bulk)")
    def action_offer_and_notify(self, request, queryset):
        from django.utils import timezone
        from admissions.models import AdmissionOffer
        from admissions.services.notify import email_offer_notice

        offered = 0
        emailed = 0
        for app in queryset:
            try:
                # Offer admission
                offer, _ = AdmissionOffer.objects.get_or_create(application=app)
                offer.status = AdmissionOffer.Status.PENDING
                offer.offered_on = offer.offered_on or timezone.now()
                offer.save(update_fields=["status", "offered_on", "updated_at"])
                app.status = Application.Status.OFFERED
                app.save(update_fields=["status", "updated_at"])
                offered += 1

                if email_offer_notice(app):
                    emailed += 1
            except Exception:
                continue
        self.message_user(request, f"Offered {offered} and emailed {emailed} applicant(s)")


@admin.register(AdmissionOffer)
class AdmissionOfferAdmin(admin.ModelAdmin):
    list_display = ("application", "status", "offered_on", "responded_on")
    list_filter = ("status",)
    search_fields = ("application__reference",)


@admin.register(EducationHistory)
class EducationHistoryAdmin(admin.ModelAdmin):
    list_display = ("application", "institution_name", "qualification", "start_year", "end_year")
    list_display_links = ("application", "institution_name")
    search_fields = ("application__reference", "institution_name", "qualification", "field_of_study")
    list_filter = ("start_year", "end_year")
    fieldsets = (
        (None, {"fields": ("application", "institution_name", "qualification", "field_of_study")}),
        ("Period", {"fields": ("start_year", "end_year", "grade"), "classes": ("collapse",)}),
    )
