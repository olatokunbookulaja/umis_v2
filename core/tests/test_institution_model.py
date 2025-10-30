# core/tests/test_institution_model.py
import io
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
import pytest
from core.models import Institution

pytestmark = pytest.mark.django_db

def test_slug_autofill_and_uniqueness():
    a = Institution.objects.create(name="Clismart University")
    b = Institution.objects.create(name="Clismart  University")  # note double space -> same slug base
    assert a.slug != "" and b.slug != ""
    assert a.slug != b.slug  # disambiguated

def test_name_case_insensitive_unique():
    Institution.objects.create(name="Alpha University")
    with pytest.raises(IntegrityError):
        Institution.objects.create(name="alpha university")

def test_logo_validations_small_image(django_file_storage, settings):
    # 1x1 transparent png (too small): simulate
    tiny_png = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
                b"\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
                b"\x00\x00\x00\nIDATx\x9cc`\x00\x00\x00\x02\x00\x01"
                b"\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82")
    f = SimpleUploadedFile("tiny.png", tiny_png, content_type="image/png")
    inst = Institution(name="Beta University", logo=f)
    with pytest.raises(Exception):
        inst.full_clean()
