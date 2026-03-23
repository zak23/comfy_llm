# ComfyUI Prompt Transmute

Build artifact for the ComfyUI custom node from `guide-PRD.md`.

## What is implemented

- `PromptTransmute` custom node with inputs/outputs from the PRD
- Provider system:
  - `ollama`
  - `openai_compatible` (`/v1/chat/completions`)
- Rewrite profiles loaded from `profiles/*.json`
- Prompt cleaning pipeline:
  - strip LLM filler/markdown
  - remove banned terms
  - dedupe repeated words
  - normalize whitespace/punctuation
- Failure behavior:
  - 10s default timeout (`PROMPT_TRANSMUTE_TIMEOUT_S` override)
  - graceful fallback to original input on provider/network failure
- Debug output with provider/model/latency/tokens/error

## Repo layout

- `comfyui-prompt-transmute/` is the plugin folder to deploy under ComfyUI custom nodes.

## Local validation (without ComfyUI)

```bash
cd comfyui-prompt-transmute
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
PYTHONPATH=. pytest -q
```

## Deploy to ComfyUI machine via git

1. Push this repo.
2. On your ComfyUI machine, clone/pull this repo.
3. Copy or symlink plugin folder:

```bash
# example path, adjust to your ComfyUI install
cd /path/to/ComfyUI/custom_nodes
ln -s /path/to/this/repo/comfyui-prompt-transmute comfyui-prompt-transmute
```

4. Install dependency in ComfyUI env:

```bash
pip install -r /path/to/this/repo/comfyui-prompt-transmute/requirements.txt
```

5. Set API keys only on ComfyUI machine env (if using remote provider):

```bash
export OPENAI_API_KEY=...
export EXCLUSV_API_KEY=...
```

6. Restart ComfyUI and add node `Prompt Transmute`.

## Notes

- No API keys are stored in workflows.
- Provider profiles are in `comfyui-prompt-transmute/config.json`.
- Rewrite behavior is controlled by JSON files in `comfyui-prompt-transmute/profiles/`.
