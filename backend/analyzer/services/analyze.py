"""Orchestrates LLM call, JSON extraction, and validation."""

from __future__ import annotations

import json
import re
from typing import Any

from django.conf import settings
from langchain_core.messages import HumanMessage, SystemMessage

from analyzer.services.llm_client import get_chat_model
from analyzer.services.prompt import RETRY_SUFFIX, SYSTEM_PROMPT, build_user_message


class AnalysisError(Exception):
    """Raised when input is invalid or the model output cannot be normalized."""

    def __init__(self, message: str, code: str = "invalid") -> None:
        super().__init__(message)
        self.code = code


def _strip_json_fences(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _parse_json(content: str) -> dict[str, Any]:
    try:
        data = json.loads(_strip_json_fences(content))
    except json.JSONDecodeError as e:
        raise AnalysisError(f"Model returned invalid JSON: {e}", code="parse_error") from e
    if not isinstance(data, dict):
        raise AnalysisError("Model JSON root must be an object.", code="parse_error")
    return data


def _normalize_payload(data: dict[str, Any]) -> dict[str, Any]:
    summary = data.get("summary_lines")
    if not isinstance(summary, list):
        raise AnalysisError("Missing or invalid summary_lines.", code="invalid_shape")
    lines = [str(x).strip() for x in summary if str(x).strip()]
    if len(lines) < 4:
        raise AnalysisError("summary_lines must contain exactly 4 non-empty lines.", code="invalid_shape")
    summary_lines = lines[:4]

    sentiment = str(data.get("sentiment", "")).lower().strip()
    if sentiment not in ("positive", "neutral", "negative"):
        raise AnalysisError("sentiment must be positive, neutral, or negative.", code="invalid_shape")

    rationale = data.get("sentiment_rationale")
    if not isinstance(rationale, str) or not rationale.strip():
        raise AnalysisError("Missing sentiment_rationale.", code="invalid_shape")
    sentiment_rationale = rationale.strip()

    highlights_raw = data.get("highlights")
    if not isinstance(highlights_raw, list) or len(highlights_raw) < 1:
        raise AnalysisError("highlights must be a non-empty array.", code="invalid_shape")

    highlights: list[dict[str, str]] = []
    for item in highlights_raw[:8]:
        if not isinstance(item, dict):
            continue
        t = item.get("text")
        em = item.get("emoji")
        if not isinstance(t, str) or not t.strip():
            continue
        if not isinstance(em, str) or not em.strip():
            continue
        reason = item.get("reason", "")
        highlights.append(
            {
                "text": t.strip(),
                "emoji": em.strip()[:16],
                "reason": (reason.strip() if isinstance(reason, str) else ""),
            }
        )

    if len(highlights) < 3:
        raise AnalysisError("Need at least 3 valid highlight objects with text and emoji.", code="invalid_shape")
    highlights = highlights[:6]

    return {
        "summary_lines": summary_lines,
        "sentiment": sentiment,
        "sentiment_rationale": sentiment_rationale,
        "highlights": highlights,
    }


def run_analysis(text: str) -> dict[str, Any]:
    stripped = (text or "").strip()
    if len(stripped) < settings.MIN_INPUT_CHARS:
        raise AnalysisError(
            f"Text is too short for reliable analysis (minimum {settings.MIN_INPUT_CHARS} characters).",
            code="input_too_short",
        )

    llm = get_chat_model()
    user_content = build_user_message(stripped)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_content),
    ]
    first = llm.invoke(messages)
    content = getattr(first, "content", None) or ""
    if isinstance(content, list):
        content = "".join(
            part.get("text", "") if isinstance(part, dict) else str(part) for part in content
        )

    try:
        data = _parse_json(str(content))
        return _normalize_payload(data)
    except AnalysisError:
        messages.append(HumanMessage(content=RETRY_SUFFIX))
        second = llm.invoke(messages)
        content2 = getattr(second, "content", None) or ""
        if isinstance(content2, list):
            content2 = "".join(
                part.get("text", "") if isinstance(part, dict) else str(part) for part in content2
            )
        data2 = _parse_json(str(content2))
        return _normalize_payload(data2)
