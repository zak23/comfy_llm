from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

PLUGIN_DIR = Path(__file__).resolve().parent
PROFILES_DIR = PLUGIN_DIR / "profiles"
CONFIG_PATH = PLUGIN_DIR / "config.json"
if str(PLUGIN_DIR) not in sys.path:
    sys.path.insert(0, str(PLUGIN_DIR))

from providers.ollama import OllamaProvider
from providers.openai_compatible import OpenAICompatibleProvider
from utils.cleaner import clean_output


def _safe_json_load(path: Path, fallback: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


def _load_rewrite_profiles() -> Dict[str, Dict[str, Any]]:
    profiles: Dict[str, Dict[str, Any]] = {}
    for file in sorted(PROFILES_DIR.glob("*.json")):
        data = _safe_json_load(file, {})
        name = data.get("name") or file.stem
        profiles[name] = data
    return profiles


def _load_provider_profiles() -> List[Dict[str, Any]]:
    config = _safe_json_load(CONFIG_PATH, {"profiles": []})
    items = config.get("profiles")
    if not isinstance(items, list):
        return []
    return [p for p in items if isinstance(p, dict) and p.get("name")]


def _provider_names() -> List[str]:
    names = [p["name"] for p in _load_provider_profiles()]
    return names or ["Local Ollama"]


def _rewrite_profile_names() -> List[str]:
    names = list(_load_rewrite_profiles().keys())
    return names or ["Anime to Photoreal"]


def _provider_from_profile(profile_name: str):
    providers = _load_provider_profiles()
    lookup = {item["name"]: item for item in providers}
    profile = lookup.get(profile_name)

    if not profile:
        return OllamaProvider(base_url="http://127.0.0.1:11434"), {
            "name": "Local Ollama",
            "type": "ollama",
            "default_model": "qwen2.5:14b",
        }

    ptype = profile.get("type")
    base_url = profile.get("base_url", "").rstrip("/")

    if ptype == "openai_compatible":
        return (
            OpenAICompatibleProvider(
                base_url=base_url,
                api_key_env=profile.get("api_key_env"),
            ),
            profile,
        )

    if ptype == "ollama":
        return OllamaProvider(base_url=base_url), profile

    raise ValueError(f"Unsupported provider type: {ptype}")


def _serialize_debug(data: Dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=True)


class PromptTransmute:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "input_text": ("STRING", {"multiline": True, "default": ""}),
                "profile": (_rewrite_profile_names(),),
                "provider_profile": (_provider_names(),),
                "model_override": ("STRING", {"default": ""}),
                "temperature": (
                    "FLOAT",
                    {"default": 0.2, "min": 0.0, "max": 2.0, "step": 0.05},
                ),
                "max_tokens": (
                    "INT",
                    {"default": 512, "min": 16, "max": 4096, "step": 1},
                ),
                "strict_mode": ("BOOLEAN", {"default": True}),
                "output_format": (["text", "json"],),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("prompt", "raw_response", "debug")
    FUNCTION = "execute"
    CATEGORY = "Prompt/LLM"

    def execute(
        self,
        input_text: str,
        profile: str,
        provider_profile: str,
        model_override: str,
        temperature: float,
        max_tokens: int,
        strict_mode: bool,
        output_format: str,
    ) -> Tuple[str, str, str]:
        started = time.perf_counter()
        rewrite_profiles = _load_rewrite_profiles()
        selected_rewrite = rewrite_profiles.get(profile, {})
        banned_terms = selected_rewrite.get("banned_terms") or []
        system_prompt = selected_rewrite.get(
            "system_prompt",
            "Rewrite the input into a concise, production image prompt. Output only the prompt.",
        )

        provider_name = "unknown"
        model = "unknown"
        raw_response = ""

        try:
            provider, provider_config = _provider_from_profile(provider_profile)
            provider_name = provider_config.get("type", "unknown")
            model = model_override.strip() or provider_config.get("default_model", "")
            timeout_s = int(os.getenv("PROMPT_TRANSMUTE_TIMEOUT_S", "10"))

            generated = provider.generate(
                prompt=input_text,
                system_prompt=system_prompt,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout_s=timeout_s,
            )

            raw_text = str(generated.get("text") or "")
            raw_response = json.dumps(generated.get("raw") or {}, ensure_ascii=True)

            cleaned = clean_output(raw_text, banned_terms if strict_mode else [])
            final_prompt = cleaned or input_text

            if output_format == "json":
                final_prompt = json.dumps(
                    {
                        "prompt": final_prompt,
                        "profile": profile,
                        "provider": provider_profile,
                    },
                    ensure_ascii=True,
                )

            latency_ms = int((time.perf_counter() - started) * 1000)
            debug = _serialize_debug(
                {
                    "provider": provider_name,
                    "model": model,
                    "latency_ms": latency_ms,
                    "tokens_used": generated.get("tokens_used"),
                    "strict_mode": strict_mode,
                }
            )
            return (final_prompt, raw_response, debug)

        except Exception as exc:
            latency_ms = int((time.perf_counter() - started) * 1000)
            fallback = input_text
            if output_format == "json":
                fallback = json.dumps(
                    {
                        "prompt": input_text,
                        "error": str(exc),
                    },
                    ensure_ascii=True,
                )

            debug = _serialize_debug(
                {
                    "provider": provider_name,
                    "model": model,
                    "latency_ms": latency_ms,
                    "tokens_used": None,
                    "error": str(exc),
                    "fallback": True,
                }
            )
            return (fallback, raw_response, debug)


NODE_CLASS_MAPPINGS = {
    "PromptTransmute": PromptTransmute,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PromptTransmute": "Prompt Transmute",
}
