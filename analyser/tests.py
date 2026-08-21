from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from .forms import AnalysisForm
from .models import Analysis, Feedback
from .services import demo_analyse, risk_level, validate_report

class FormTests(TestCase):
    def test_requires_input(self):
        form = AnalysisForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn("Add a message", str(form.errors))

    def test_invalid_image_type(self):
        upload = SimpleUploadedFile("bad.txt", b"not an image", content_type="text/plain")
        self.assertFalse(AnalysisForm(data={}, files={"screenshot": upload}).is_valid())

    def test_large_image(self):
        upload = SimpleUploadedFile("huge.png", b"x" * (5 * 1024 * 1024 + 1), content_type="image/png")
        self.assertFalse(AnalysisForm(data={}, files={"screenshot": upload}).is_valid())

    def test_unsafe_url(self):
        for url in ("javascript:alert(1)", "data:text/html,hello", "file:///tmp/a"):
            with self.subTest(url=url):
                self.assertFalse(AnalysisForm(data={"url": url}).is_valid())

class RuleTests(TestCase):
    def test_boundaries(self):
        self.assertEqual([risk_level(x) for x in (0, 24, 25, 49, 50, 74, 75, 100)],
                         ["low", "low", "moderate", "moderate", "high", "high", "critical", "critical"])

    def test_payment_detection(self):
        report = demo_analyse("Pay ₹999 today to confirm your seat.")
        self.assertIn("Upfront payment request", [x["title"] for x in report["red_flags"]])

    def test_otp_detection(self):
        report = demo_analyse("Please send your OTP now.")
        self.assertIn("Sensitive credential request", [x["title"] for x in report["red_flags"]])

    def test_guaranteed_returns(self):
        report = demo_analyse("Guaranteed return: double your money.")
        self.assertIn("Guaranteed returns", [x["title"] for x in report["red_flags"]])

    def test_ordinary_not_critical(self):
        self.assertNotEqual(demo_analyse("Dinner is at 7. See you soon.")["risk_level"], "critical")

    def test_validator_clamps_and_ignores_unexpected(self):
        report = validate_report({"risk_score": 999, "confidence": "certain", "unexpected": "fine"})
        self.assertEqual(report["risk_score"], 100)
        self.assertEqual(report["risk_level"], "critical")
        self.assertEqual(report["confidence"], "low")

    @patch("analyser.services.json.loads")
    def test_gemini_response_validation_mock(self, loads):
        loads.return_value = {"risk_score": -10, "summary": "test"}
        self.assertEqual(validate_report(loads("{}"))["risk_score"], 0)

@override_settings(GEMINI_API_KEY="")
class ViewTests(TestCase):
    def test_valid_text_submission(self):
        response = self.client.post(reverse("analyse"), {"message": "Hello, are we still meeting?", "category": "social"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Analysis.objects.count(), 1)
        self.assertEqual(Analysis.objects.get().analysis_source, "demo")

    def _create_for_client(self, client):
        session = client.session
        session.save()
        return Analysis.objects.create(session_identifier=session.session_key, report={
            "summary": "Test", "red_flags": [], "positive_signals": [], "recommended_actions": [], "verification_questions": [], "limitations": []
        })

    def test_report_session_privacy(self):
        item = self._create_for_client(self.client)
        self.assertEqual(self.client.get(reverse("report", args=[item.pk])).status_code, 200)
        self.assertEqual(self.client_class().get(reverse("report", args=[item.pk])).status_code, 404)

    def test_feedback_submission(self):
        item = self._create_for_client(self.client)
        response = self.client.post(reverse("feedback", args=[item.pk]), {"helpful": "true", "comment": ""})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Feedback.objects.get().helpful)

    def test_history_clearing(self):
        self._create_for_client(self.client)
        response = self.client.post(reverse("clear_history"), {"confirm": "yes"})
        self.assertRedirects(response, reverse("history"))
        self.assertEqual(Analysis.objects.count(), 0)
