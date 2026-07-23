"""Backwards-compatible re-export of the new unified GeminiLLM.

Historically this file configured the legacy ``google.generativeai`` SDK at
import time (which crashed when ``GEMINI_API_KEY`` was unset). The real
implementation now lives in ``llm/gemini_llm.py`` and defers client creation
to ``__init__``.
"""
from llm.gemini_llm import GeminiLLM

__all__ = ["GeminiLLM"]