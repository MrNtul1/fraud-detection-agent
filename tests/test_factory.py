import pytest

from llm import get_llm, SUPPORTED_PROVIDERS
from llm.base import BaseLLM


def test_unsupported_provider_raises():
    with pytest.raises(ValueError):
        get_llm("not-a-real-provider")


def test_supported_providers_list():
    assert set(SUPPORTED_PROVIDERS) == {"nvidia", "openai", "anthropic", "gemini", "openrouter"}


def test_factory_returns_base_llm():
    llm = get_llm("openai", api_key="sk-test-dummy-key")
    assert isinstance(llm, BaseLLM)
    assert llm.provider == "openai"