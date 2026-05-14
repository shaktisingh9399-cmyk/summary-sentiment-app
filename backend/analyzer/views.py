from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from analyzer.models import AnalysisLog
from analyzer.serializers import AnalyzeRequestSerializer, AnalyzeResponseSerializer
from analyzer.services.analyze import AnalysisError, run_analysis


class AnalyzeView(APIView):
    """POST JSON body: { \"text\": \"...\" } -> summary, sentiment, highlights."""

    def post(self, request, *args, **kwargs):
        ser = AnalyzeRequestSerializer(data=request.data)
        if not ser.is_valid():
            return Response(
                {"detail": "Invalid request.", "errors": ser.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        text = ser.validated_data["text"].strip()
        if not text:
            return Response(
                {"detail": "Text cannot be empty.", "code": "empty"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = run_analysis(text)
        except AnalysisError as e:
            code = getattr(e, "code", "invalid")
            http = status.HTTP_400_BAD_REQUEST
            if code == "parse_error":
                http = status.HTTP_502_BAD_GATEWAY
            return Response({"detail": str(e), "code": code}, status=http)
        except RuntimeError as e:
            return Response({"detail": str(e), "code": "config"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as e:
            body: dict = {"detail": "Upstream model error.", "code": "model_error"}
            if settings.DEBUG:
                body["debug"] = str(e)
            return Response(body, status=status.HTTP_502_BAD_GATEWAY)

        out = AnalyzeResponseSerializer(data=result)
        if not out.is_valid():
            return Response(
                {"detail": "Internal validation failed.", "errors": out.errors},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            AnalysisLog.objects.create(
                text_preview=text[:500],
                sentiment=result["sentiment"],
                summary_line_count=len(result["summary_lines"]),
            )
        except Exception:
            pass

        return Response(out.validated_data, status=status.HTTP_200_OK)
