from rest_framework import serializers


class AnalyzeRequestSerializer(serializers.Serializer):
    text = serializers.CharField(allow_blank=False, trim_whitespace=False)


class HighlightSerializer(serializers.Serializer):
    text = serializers.CharField()
    emoji = serializers.CharField(max_length=16)
    reason = serializers.CharField(required=False, allow_blank=True)


class AnalyzeResponseSerializer(serializers.Serializer):
    summary_lines = serializers.ListField(child=serializers.CharField(), min_length=4, max_length=4)
    sentiment = serializers.ChoiceField(choices=["positive", "neutral", "negative"])
    sentiment_rationale = serializers.CharField()
    highlights = serializers.ListField(
        child=HighlightSerializer(), min_length=3, max_length=6
    )
