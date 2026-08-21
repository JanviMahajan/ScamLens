import uuid
from django.db import models

class Analysis(models.Model):
    CATEGORY_CHOICES = [
        ("job", "Job or internship"), ("shopping", "Shopping"), ("subscription", "Subscription"),
        ("payment", "Payment"), ("investment", "Investment"), ("rental", "Rental"),
        ("social", "Social media"), ("other", "Other"),
    ]
    LEVEL_CHOICES = [(x, x.title()) for x in ("low", "moderate", "high", "critical")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    submitted_text = models.TextField(blank=True)
    submitted_hostname = models.CharField(max_length=255, blank=True)
    risk_score = models.PositiveSmallIntegerField(default=0)
    risk_level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default="low")
    confidence = models.CharField(max_length=10, default="low")
    report = models.JSONField(default=dict)
    analysis_source = models.CharField(max_length=10, default="demo")
    session_identifier = models.CharField(max_length=40, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

class Feedback(models.Model):
    analysis = models.ForeignKey(Analysis, on_delete=models.CASCADE, related_name="feedback")
    helpful = models.BooleanField()
    comment = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
