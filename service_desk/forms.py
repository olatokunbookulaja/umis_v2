from __future__ import annotations

from django import forms

from service_desk.models import Request
from service_desk.models import RequestComment


class RequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ["subject", "body", "priority"]


class RequestCommentForm(forms.ModelForm):
    class Meta:
        model = RequestComment
        fields = ["body"]
