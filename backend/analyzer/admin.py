from django.contrib import admin

from analyzer.models import AnalysisLog


@admin.register(AnalysisLog)
class AnalysisLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "sentiment", "summary_line_count", "text_preview")
    list_filter = ("sentiment",)
    search_fields = ("text_preview",)
