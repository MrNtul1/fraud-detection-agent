"""
Stores the LLM provider API key. NOTE: this uses basic reversible obfuscation only,
suitable for local/dev use. For production, swap _obfuscate/_deobfuscate for a real
secrets manager (e.g. env-injected secret, AWS Secrets Manager, Vault) — do not ship
this as-is if the key has real value.
"""
import base64
from . import db

_SETTING_KEY = "llm_api_key"
_PROVIDER_KEY = "llm_provider"


def _obfuscate(raw: str) -> str:
    return base64.b64encode(raw.encode()).decode()


def _deobfuscate(stored: str) -> str:
    return base64.b64decode(stored.encode()).decode()


def _mask(raw: str) -> str:
    if len(raw) <= 4:
        return "*" * len(raw)
    return f"{raw[:2]}{'*' * (len(raw) - 6)}{raw[-4:]}"


def get_status() -> dict:
    provider = db.get_setting(_PROVIDER_KEY) or "none"
    stored = db.get_setting(_SETTING_KEY)
    if not stored:
        return {"provider": provider, "configured": False, "masked_key": None}
    return {"provider": provider, "configured": True, "masked_key": _mask(_deobfuscate(stored))}


def set_key(provider: str, api_key: str):
    db.set_setting(_PROVIDER_KEY, provider)
    db.set_setting(_SETTING_KEY, _obfuscate(api_key))


def clear_key():
    db.set_setting(_PROVIDER_KEY, "none")
    db.set_setting(_SETTING_KEY, "")
