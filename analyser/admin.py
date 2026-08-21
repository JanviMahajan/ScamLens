from django.contrib import admin
from .models import Analysis, Feedback

@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "category", "risk_score", "risk_level", "analysis_source", "created_at")
    readonly_fields = ("id", "created_at")

admin.site.register(Feedback)
