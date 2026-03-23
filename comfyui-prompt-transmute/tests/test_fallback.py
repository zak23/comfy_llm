import importlib.util
import json
from pathlib import Path


def _load_nodes_module():
    root = Path(__file__).resolve().parents[1]
    nodes_path = root / "nodes.py"
    spec = importlib.util.spec_from_file_location("prompt_transmute_nodes", str(nodes_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def test_fallback_on_provider_failure(monkeypatch):
    nodes = _load_nodes_module()

    def boom(_):
        raise RuntimeError("offline")

    monkeypatch.setattr(nodes, "_provider_from_profile", boom)
    node = nodes.PromptTransmute()
    prompt, raw, debug = node.execute(
        input_text="anime girl with big eyes and blue hair",
        profile="Anime to Photoreal",
        provider_profile="Local Ollama",
        model_override="",
        temperature=0.2,
        max_tokens=128,
        strict_mode=True,
        output_format="text",
    )

    assert prompt == "anime girl with big eyes and blue hair"
    assert raw == ""
    parsed_debug = json.loads(debug)
    assert parsed_debug.get("fallback") is True
