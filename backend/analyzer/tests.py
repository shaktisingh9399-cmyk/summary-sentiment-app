import os
from unittest.mock import patch

from django.test import TestCase, override_settings

from analyzer.fixtures import UT_SAMPLE_TEXT
from analyzer.services.analyze import AnalysisError, _normalize_payload, run_analysis
from analyzer.services.llm_client import resolve_llm_provider


class NormalizePayloadTests(TestCase):
    def test_valid_minimal(self) -> None:
        data = {
            "summary_lines": ["a", "b", "c", "d"],
            "sentiment": "neutral",
            "sentiment_rationale": "Balanced tone.",
            "highlights": [
                {"text": "x", "emoji": "😐", "reason": "r1"},
                {"text": "y", "emoji": "📎", "reason": "r2"},
                {"text": "z", "emoji": "📌", "reason": "r3"},
            ],
        }
        out = _normalize_payload(data)
        self.assertEqual(len(out["summary_lines"]), 4)
        self.assertEqual(out["sentiment"], "neutral")
        self.assertEqual(len(out["highlights"]), 3)


class ResolveLlmProviderTests(TestCase):
    def test_auto_prefers_gemini_when_google_key_set(self) -> None:
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "auto",
                "GOOGLE_API_KEY": "test-google-key",
                "GEMINI_API_KEY": "",
                "AZURE_OPENAI_ENDPOINT": "",
                "AZURE_OPENAI_API_KEY": "",
            },
            clear=False,
        ):
            self.assertEqual(resolve_llm_provider(), "gemini")

    def test_auto_uses_azure_when_only_azure_configured(self) -> None:
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "auto",
                "GOOGLE_API_KEY": "",
                "GEMINI_API_KEY": "",
                "AZURE_OPENAI_ENDPOINT": "https://example.openai.azure.com",
                "AZURE_OPENAI_API_KEY": "azure-key",
            },
            clear=False,
        ):
            self.assertEqual(resolve_llm_provider(), "azure")

    def test_explicit_azure(self) -> None:
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "azure",
                "GOOGLE_API_KEY": "x",
                "AZURE_OPENAI_ENDPOINT": "https://example.openai.azure.com",
                "AZURE_OPENAI_API_KEY": "azure-key",
            },
            clear=False,
        ):
            self.assertEqual(resolve_llm_provider(), "azure")

    def test_unknown_explicit_falls_back_to_gemini_when_google_key_set(self) -> None:
        with patch.dict(
            os.environ,
            {
                "LLM_PROVIDER": "typo-or-legacy-value",
                "GOOGLE_API_KEY": "gk",
                "AZURE_OPENAI_ENDPOINT": "",
                "AZURE_OPENAI_API_KEY": "",
            },
            clear=False,
        ):
            self.assertEqual(resolve_llm_provider(), "gemini")


class UtSampleStringTests(TestCase):
    def test_ut_sample_meets_default_minimum_length(self) -> None:
        self.assertGreaterEqual(len(UT_SAMPLE_TEXT), 80)

    def test_ut_sample_round_trips_utf8(self) -> None:
        encoded = UT_SAMPLE_TEXT.encode("utf-8")
        self.assertEqual(encoded.decode("utf-8"), UT_SAMPLE_TEXT)
        self.assertIn("🙏", UT_SAMPLE_TEXT)


@override_settings(MIN_INPUT_CHARS=10)
class RunAnalysisInputTests(TestCase):
    def test_short_input_raises(self) -> None:
        with self.assertRaises(AnalysisError) as ctx:
            run_analysis("short")
        self.assertEqual(ctx.exception.code, "input_too_short")
