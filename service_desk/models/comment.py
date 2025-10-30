from __future__ import annotations

from django.conf import settings
from django.db import models

try:
    from .request import Request  # type: ignore
except Exception:
    Request = None  # type: ignore


class RequestComment(models.Model):
    if Request is not None:
        request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name="comments")
    else:
        request = models.ForeignKey("service_desk.Request", on_delete=models.CASCADE, related_name="+")  # type: ignore
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Comment by {self.user_id} on {self.request_id}"

