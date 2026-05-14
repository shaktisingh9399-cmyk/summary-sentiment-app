from django.urls import path

from analyzer.views import AnalyzeView

urlpatterns = [
    path("analyze/", AnalyzeView.as_view(), name="analyze"),
]
