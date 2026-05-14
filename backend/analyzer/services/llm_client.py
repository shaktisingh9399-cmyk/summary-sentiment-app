"""Chat model factory: Google Gemini (local dev) or Azure OpenAI–compatible (e.g. hosted Gemini)."""

from __future__ import annotations

import os

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import AzureChatOpenAI


def _google_api_key() -> str:
    return (os.getenv("GOOGLE_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")).strip()


def _azure_configured() -> bool:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
    key = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
    return bool(endpoint and key)


def resolve_llm_provider() -> str:
    """Return ``gemini`` or ``azure`` based on ``LLM_PROVIDER`` and available credentials."""
    explicit = os.getenv("LLM_PROVIDER", "").strip().lower()
    if explicit in ("gemini", "google"):
        return "gemini"
    if explicit in ("azure", "azure_openai", "openai"):
        return "azure"
    if explicit in ("auto", ""):
        if _google_api_key():
            return "gemini"
        if _azure_configured():
            return "azure"
    # Unknown LLM_PROVIDER value: fall back to auto-style detection instead of failing hard.
    if _google_api_key():
        return "gemini"
    if _azure_configured():
        return "azure"
    raise RuntimeError(
        "Could not choose an LLM provider. Set LLM_PROVIDER to gemini or azure, and set "
        "GOOGLE_API_KEY (or GEMINI_API_KEY) for Gemini, or AZURE_OPENAI_ENDPOINT + "
        "AZURE_OPENAI_API_KEY for Azure."
    )


def _get_gemini() -> BaseChatModel:
    api_key = _google_api_key()
    if not api_key:
        raise RuntimeError(
            "LLM_PROVIDER is gemini (or auto) but GOOGLE_API_KEY / GEMINI_API_KEY is missing. "
            "Add your Google AI Studio key for local development."
        )
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
    temperature = float(os.getenv("GEMINI_TEMPERATURE", "1.0"))
    return ChatGoogleGenerativeAI(
        model=model,
        temperature=temperature,
        google_api_key=api_key,
        max_retries=2,
    )


def _get_azure() -> BaseChatModel:
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    api_key = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "google-gemini-flash")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
    temperature = float(os.getenv("AZURE_OPENAI_TEMPERATURE", "1.0"))

    if not endpoint or not api_key:
        raise RuntimeError(
            "LLM_PROVIDER is azure but AZURE_OPENAI_ENDPOINT or AZURE_OPENAI_API_KEY is missing."
        )

    return AzureChatOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version=api_version,
        azure_deployment=deployment,
        temperature=temperature,
        max_retries=2,
    )


def get_chat_model() -> BaseChatModel:
    provider = resolve_llm_provider()
    if provider == "gemini":
        return _get_gemini()
    return _get_azure()
