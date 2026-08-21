import ipaddress
from io import BytesIO
from urllib.parse import urlparse
from django import forms
from PIL import Image, UnidentifiedImageError
from .models import Analysis

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024

class AnalysisForm(forms.Form):
    message = forms.CharField(required=False, max_length=12000, widget=forms.Textarea(attrs={
        "class": "form-control", "rows": 8, "placeholder": "Paste the suspicious message exactly as you received it…"
    }))
    screenshot = forms.FileField(required=False, widget=forms.FileInput(attrs={
        "class": "visually-hidden", "accept": ".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp", "id": "id_screenshot"
    }))
    url = forms.CharField(required=False, max_length=2048, widget=forms.TextInput(attrs={
        "class": "form-control", "placeholder": "https://example.com/offer"
    }))
    category = forms.ChoiceField(required=False, choices=[("", "Select a category (optional)")] + Analysis.CATEGORY_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}))

    def clean_screenshot(self):
        upload = self.cleaned_data.get("screenshot")
        if not upload:
            return upload
        if upload.size > MAX_IMAGE_SIZE:
            raise forms.ValidationError("Image must be 5 MB or smaller.")
        try:
            data = upload.read()
            image = Image.open(BytesIO(data))
            image.verify()
            if image.format not in ALLOWED_FORMATS:
                raise forms.ValidationError("Use a JPG, JPEG, PNG or WEBP image.")
            upload.seek(0)
        except (UnidentifiedImageError, OSError):
            raise forms.ValidationError("This file is not a valid supported image.")
        return upload

    def clean_url(self):
        value = self.cleaned_data.get("url", "").strip()
        if not value:
            return ""
        parsed = urlparse(value)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            raise forms.ValidationError("Enter a complete http:// or https:// URL. Other schemes are not allowed.")
        return value

    def clean(self):
        cleaned = super().clean()
        if not any([cleaned.get("message", "").strip(), cleaned.get("screenshot"), cleaned.get("url", "").strip()]):
            raise forms.ValidationError("Add a message, screenshot, or URL to analyse.")
        return cleaned

class FeedbackForm(forms.Form):
    helpful = forms.TypedChoiceField(choices=(("true", "Helpful"), ("false", "Not helpful")), coerce=lambda x: x == "true")
    comment = forms.CharField(required=False, max_length=500)
