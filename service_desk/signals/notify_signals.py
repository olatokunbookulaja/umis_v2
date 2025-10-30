from __future__ import annotations

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from service_desk.models import Request, RequestComment
from service_desk.services.notify import notify_request_status, notify_request_comment


@receiver(pre_save, sender=Request, dispatch_uid="service_desk.request.pre_save")
def _on_request_pre_save(sender, instance: Request, **kwargs):
    try:
        if instance.pk:
            prev = Request.objects.filter(pk=instance.pk).only("status").first()
            instance._status_changed = bool(prev and prev.status != instance.status)
        else:
            instance._status_changed = True
    except Exception:
        instance._status_changed = False


@receiver(post_save, sender=Request, dispatch_uid="service_desk.request.post_save")
def _on_request_post_save(sender, instance: Request, created, **kwargs):
    try:
        if getattr(instance, "_status_changed", False):
            notify_request_status(instance)
    except Exception:
        pass


@receiver(post_save, sender=RequestComment, dispatch_uid="service_desk.comment.post_save")
def _on_comment_post_save(sender, instance: RequestComment, created, **kwargs):
    if not created:
        return
    try:
        notify_request_comment(instance)
    except Exception:
        pass

