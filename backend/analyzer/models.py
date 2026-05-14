from django.db import models


class AnalysisLog(models.Model):
    """Optional persistence for analytics and Postgres usage."""

    created_at = models.DateTimeField(auto_now_add=True)
    text_preview = models.CharField(max_length=500, blank=True)
    sentiment = models.CharField(max_length=16, blank=True)
    summary_line_count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.sentiment or '?'} @ {self.created_at:%Y-%m-%d %H:%M}"
