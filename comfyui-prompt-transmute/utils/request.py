from __future__ import annotations

from typing import Any, Dict, Optional

import requests


def post_json(
    url: str,
    payload: Dict[str, Any],
    headers: Optional[Dict[str, str]] = None,
    timeout_s: int = 10,
) -> Dict[str, Any]:
    response = requests.post(url, json=payload, headers=headers or {}, timeout=timeout_s)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        raise RuntimeError("Expected JSON object response")
    return data
