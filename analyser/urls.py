from django.urls import path
from . import views

urlpatterns = [
    path("", views.landing, name="landing"), path("analyse/", views.analyse_view, name="analyse"),
    path("report/<uuid:pk>/", views.report, name="report"), path("history/", views.history, name="history"),
    path("history/clear/", views.clear_history, name="clear_history"), path("report/<uuid:pk>/feedback/", views.feedback, name="feedback"),
]
