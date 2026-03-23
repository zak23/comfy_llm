from __future__ import annotations

from typing import Dict, Optional

from providers.base import LLMProvider
from utils.request import post_json


class OllamaProvider(LLMProvider):
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int,
        timeout_s: int,
    ) -> Dict[str, Optional[object]]:
        composite = f"{system_prompt.strip()}\n\nInput:\n{prompt.strip()}\n\nOutput only the rewritten prompt."
        payload = {
            "model": model,
            "prompt": composite,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        response = post_json(
            f"{self.base_url}/api/generate",
            payload=payload,
            headers={"Content-Type": "application/json"},
            timeout_s=timeout_s,
        )

        text = response.get("response")
        if not isinstance(text, str):
            raise RuntimeError("Ollama response missing response text")

        tokens_used = response.get("eval_count")
        return {"text": text, "tokens_used": tokens_used, "raw": response}
