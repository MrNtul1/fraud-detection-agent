"""Backwards-compatible re-export of the new unified OpenRouterLLM.

The original implementation is now part of the ``llm`` package and conforms to
the ``BaseLLM`` interface.
"""
from llm.openrouter_llm import OpenRouterLLM

__all__ = ["OpenRouterLLM"]