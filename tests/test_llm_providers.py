from llm.anthropic_llm import AnthropicLLM
from llm.gemini_llm import GeminiLLM
from llm.nvidia_llm import NvidiaLLM
from llm.openai_llm import OpenAILLM
from llm.openrouter_llm import OpenRouterLLM


def test_provider_wrappers_accept_injected_keys():
    providers = [
        OpenAILLM(api_key="test"),
        NvidiaLLM(api_key="test"),
        OpenRouterLLM(api_key="test"),
        AnthropicLLM(api_key="test"),
        GeminiLLM(api_key="test"),
    ]

    assert {provider.provider for provider in providers} == {
        "openai",
        "nvidia",
        "openrouter",
        "anthropic",
        "gemini",
    }
