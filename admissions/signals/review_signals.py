from __future__ import annotations

from django.db.models.signals import post_save
from django.dispatch import receiver

from admissions.models import ApplicationReview, AdmissionOffer


@receiver(post_save, sender=ApplicationReview, dispatch_uid="admissions.review.post_save")
def _on_review_saved(sender, instance: ApplicationReview, created, **kwargs):
    app = instance.application
    try:
        if instance.is_complete and instance.has_required_docs and instance.is_eligible:
            # Offer admission
            if app.status not in {app.Status.OFFERED, app.Status.ACCEPTED}:
                app.status = app.Status.OFFERED
                app.save(update_fields=["status", "updated_at"])
            AdmissionOffer.objects.get_or_create(application=app)
        else:
            # Move to under review if submitted
            if app.status == app.Status.SUBMITTED:
                app.status = app.Status.UNDER_REVIEW
                app.save(update_fields=["status", "updated_at"])
    except Exception:
        # Never break request on signal
        pass

