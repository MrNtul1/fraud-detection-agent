import base64
import os

from . import db

_SETTING_KEY = "llm_api_key"
_PROVIDER_KEY = "llm_provider"
_ALLOW_LOCAL_SECRET_STORAGE = "FRAUD_DASHBOARD_ALLOW_INSECURE_LOCAL_SECRETS"
_DASHBOARD_SECRET_KEY = "FRAUD_DASHBOARD_LLM_API_KEY"
_DASHBOARD_PROVIDER_KEY = "FRAUD_DASHBOARD_LLM_PROVIDER"
_PROVIDER_ENV_KEYS = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GEMINI_API_KEY",
    "nvidia": "NVIDIA_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
}


def _local_secret_storage_enabled() -> bool:
    return os.getenv(_ALLOW_LOCAL_SECRET_STORAGE, "").lower() in {"1", "true", "yes"}


def _obfuscate(raw: str) -> str:
    return base64.b64encode(raw.encode()).decode()


def _deobfuscate(stored: str) -> str:
    return base64.b64decode(stored.encode()).decode()


def _mask(raw: str) -> str:
    if len(raw) <= 4:
        return "*" * len(raw)
    return f"{raw[:2]}{'*' * (len(raw) - 6)}{raw[-4:]}"


def get_status() -> dict:
    provider, api_key, source = get_configured_secret()
    if not api_key:
        return {"provider": provider, "configured": False, "masked_key": None}
    return {"provider": provider, "configured": True, "masked_key": f"{source}:{_mask(api_key)}"}


def set_key(provider: str, api_key: str):
    if not _local_secret_storage_enabled():
        raise RuntimeError(
            "Local database key storage is disabled. Set provider keys through environment "
            "variables, or set FRAUD_DASHBOARD_ALLOW_INSECURE_LOCAL_SECRETS=true for local dev."
        )
    db.set_setting(_PROVIDER_KEY, provider)
    db.set_setting(_SETTING_KEY, _obfuscate(api_key))


def clear_key():
    db.set_setting(_PROVIDER_KEY, "none")
    db.set_setting(_SETTING_KEY, "")


def get_configured_secret() -> tuple[str, str | None, str]:
    provider = os.getenv(_DASHBOARD_PROVIDER_KEY) or db.get_setting(_PROVIDER_KEY) or "none"
    provider = provider.strip().lower()

    api_key = os.getenv(_DASHBOARD_SECRET_KEY)
    if api_key:
        return provider if provider != "none" else "openai", api_key, "env"

    provider_key = _PROVIDER_ENV_KEYS.get(provider)
    if provider_key and os.getenv(provider_key):
        return provider, os.getenv(provider_key), "env"

    stored = db.get_setting(_SETTING_KEY) if _local_secret_storage_enabled() else None
    if stored:
        return provider, _deobfuscate(stored), "local-dev"

    return provider, None, "none"
