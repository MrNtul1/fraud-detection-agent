from __future__ import annotations

import os
from typing import Optional

from .base import BaseLLM

SUPPORTED_PROVIDERS = ("nvidia", "openai", "anthropic", "gemini", "openrouter")


def get_llm(provider: Optional[str] = None, **kwargs) -> BaseLLM:
    """Return a configured ``BaseLLM`` for the requested provider.

    ``provider`` defaults to the ``LLM_PROVIDER`` env var, which must be one of
    nvidia | openai | anthropic | gemini | openrouter. Unspecified kwargs are
    forwarded to the provider constructor (e.g. model, api_key).

    Provider modules are imported lazily so the package can be used even when
    only some provider SDKs are installed.
    """
    provider = (provider or os.getenv("LLM_PROVIDER", "openai")).strip().lower()
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(
            f"Unsupported LLM provider '{provider}'. "
            f"Choose one of: {', '.join(SUPPORTED_PROVIDERS)}"
        )

    if provider == "nvidia":
        from .nvidia_llm import NvidiaLLM
        return NvidiaLLM(**kwargs)
    if provider == "openai":
        from .openai_llm import OpenAILLM
        return OpenAILLM(**kwargs)
    if provider == "anthropic":
        from .anthropic_llm import AnthropicLLM
        return AnthropicLLM(**kwargs)
    if provider == "gemini":
        from .gemini_llm import GeminiLLM
        return GeminiLLM(**kwargs)
    if provider == "openrouter":
        from .openrouter_llm import OpenRouterLLM
        return OpenRouterLLM(**kwargs)

    raise ValueError(f"Provider '{provider}' is not wired up yet.")


LLMProvider = get_llm


