from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from admissions.models import AdmissionCycle, Application, AdmissionOffer


class OfferAcceptPromotionTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="bob", password="pass", email="b@example.com")
        self.cycle = AdmissionCycle.objects.create(title="2025/2026", status=AdmissionCycle.Status.OPEN, is_active=True)
        self.app = Application.objects.create(user=self.user, cycle=self.cycle, reference="APP-TEST-1", status=Application.Status.DRAFT)

    def test_accept_offer_creates_student_profile(self):
        self.client.login(username="bob", password="pass")
        url = reverse("admissions:offer_action", kwargs={"reference": self.app.reference, "action": "accept"})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)

        offer = AdmissionOffer.objects.get(application=self.app)
        self.assertEqual(offer.status, AdmissionOffer.Status.ACCEPTED)
        # StudentProfile created
        self.user.refresh_from_db()
        self.assertTrue(hasattr(self.user, "student_profile"))

