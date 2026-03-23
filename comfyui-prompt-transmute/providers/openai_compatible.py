from __future__ import annotations

import os
from typing import Dict, Optional

from providers.base import LLMProvider
from utils.request import post_json


class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, base_url: str, api_key_env: Optional[str] = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int,
        timeout_s: int,
    ) -> Dict[str, Optional[object]]:
        api_key = os.getenv(self.api_key_env, "") if self.api_key_env else ""
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        response = post_json(
            f"{self.base_url}/chat/completions",
            payload=payload,
            headers=headers,
            timeout_s=timeout_s,
        )

        choices = response.get("choices") or []
        if not choices:
            raise RuntimeError("OpenAI-compatible response missing choices")

        message = (choices[0].get("message") or {}).get("content")
        if not isinstance(message, str):
            raise RuntimeError("OpenAI-compatible response missing message content")

        usage = response.get("usage") or {}
        tokens_used = usage.get("total_tokens")

        return {"text": message, "tokens_used": tokens_used, "raw": response}
