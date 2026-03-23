from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, Optional


class LLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int,
        timeout_s: int,
    ) -> Dict[str, Optional[object]]:
        """Return {text, tokens_used, raw}. Raise on failure."""
        raise NotImplementedError
