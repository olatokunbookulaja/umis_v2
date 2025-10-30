from __future__ import annotations

from django import forms
from django.core.exceptions import ValidationError
from django.conf import settings

try:
    from academics.models import Program  # type: ignore
except Exception:
    Program = None  # type: ignore

from admissions.models import DocumentUpload
from admissions.models import EducationHistory, Referee
from admissions.models import ApplicationReview


class ApplicationStartForm(forms.Form):
    confirm = forms.BooleanField(initial=True, required=True, label="Start new application")


class ProgramChoicesForm(forms.Form):
    choice1 = forms.ModelChoiceField(queryset=Program.objects.none() if Program is None else Program.objects.filter(is_active=True).order_by("name"), required=False, label="First choice")
    choice2 = forms.ModelChoiceField(queryset=Program.objects.none() if Program is None else Program.objects.filter(is_active=True).order_by("name"), required=False, label="Second choice")
    choice3 = forms.ModelChoiceField(queryset=Program.objects.none() if Program is None else Program.objects.filter(is_active=True).order_by("name"), required=False, label="Third choice")

    def clean(self):
        cleaned = super().clean()
        picks = [cleaned.get("choice1"), cleaned.get("choice2"), cleaned.get("choice3")]
        picks = [p for p in picks if p]
        if len(set(picks)) != len(picks):
            raise ValidationError("Duplicate program choices are not allowed.")
        return cleaned


class DocumentUploadForm(forms.Form):
    doc_type = forms.ChoiceField(choices=DocumentUpload.DocType.choices)
    file = forms.FileField()
    notes = forms.CharField(max_length=255, required=False)

    def clean_file(self):
        f = self.cleaned_data["file"]
        # Size limit (MB)
        max_mb = int(getattr(settings, "ADMISSIONS_MAX_UPLOAD_MB", 10))
        if f.size and f.size > max_mb * 1024 * 1024:
            raise ValidationError(f"File too large (>{max_mb} MB)")
        # Simple content-type / extension allowlist
        allowed_ct = set(getattr(settings, "ADMISSIONS_ALLOWED_MIMES", [
            "application/pdf",
            "image/jpeg",
            "image/png",
            "image/webp",
        ]))
        if hasattr(f, "content_type") and f.content_type not in allowed_ct:
            raise ValidationError("Unsupported file type")
        return f


class EducationHistoryForm(forms.ModelForm):
    class Meta:
        model = EducationHistory
        fields = [
            "institution_name",
            "qualification",
            "field_of_study",
            "start_year",
            "end_year",
            "grade",
        ]


class RefereeForm(forms.ModelForm):
    class Meta:
        model = Referee
        fields = ["name", "email", "relationship", "letter"]


class ApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = ApplicationReview
        fields = ["is_complete", "has_required_docs", "is_eligible", "notes"]
