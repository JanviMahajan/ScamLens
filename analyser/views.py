import secrets
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from .forms import AnalysisForm, FeedbackForm
from .models import Analysis
from .services import analyse, hostname_from_url

def _session_id(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key

def landing(request): return render(request, "analyser/landing.html")

def analyse_view(request):
    form = AnalysisForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        report, source = analyse(data.get("message", ""), data.get("url", ""), data.get("screenshot"), data.get("category") or "other")
        item = Analysis.objects.create(category=data.get("category") or "other", submitted_text=data.get("message", ""),
            submitted_hostname=hostname_from_url(data.get("url", "")), risk_score=report["risk_score"], risk_level=report["risk_level"],
            confidence=report["confidence"], report=report, analysis_source=source, session_identifier=_session_id(request))
        return redirect("report", pk=item.pk)
    return render(request, "analyser/analyse.html", {"form": form})

def _owned(request, pk):
    item = get_object_or_404(Analysis, pk=pk)
    if item.session_identifier != _session_id(request):
        raise Http404("Report not found")
    return item

def report(request, pk): return render(request, "analyser/report.html", {"analysis": _owned(request, pk)})

def history(request):
    items = Analysis.objects.filter(session_identifier=_session_id(request))
    return render(request, "analyser/history.html", {"analyses": items})

@require_POST
def clear_history(request):
    if request.POST.get("confirm") == "yes":
        Analysis.objects.filter(session_identifier=_session_id(request)).delete()
        messages.success(request, "Your analysis history has been cleared.")
    return redirect("history")

@require_POST
def feedback(request, pk):
    item = _owned(request, pk)
    form = FeedbackForm(request.POST)
    if not form.is_valid(): return JsonResponse({"ok": False, "error": "Invalid feedback."}, status=400)
    item.feedback.create(**form.cleaned_data)
    return JsonResponse({"ok": True, "message": "Thanks for helping improve ScamLens."})
