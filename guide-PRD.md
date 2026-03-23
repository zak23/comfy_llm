Alright. You asked for unhinged clarity. No excuses, no “quick question boss” messages from dev.

This is **build-from-zero, ship-ready spec** for your ComfyUI plugin.

---

# 🚀 PRODUCT: **ComfyUI Prompt Transmute**

### “Turn garbage prompts into gold. Or anime into real humans. Same vibe.”

---

# 1. 🧠 CORE PURPOSE

A ComfyUI plugin that:

1. Accepts text (typically Florence caption output)
2. Sends it to an LLM (local or remote)
3. Rewrites it using a **controlled transformation profile**
4. Outputs a **clean, usable prompt for image generation**

---

# 2. 🎯 PRIMARY USE CASES

### A. Anime → Photoreal

```
Input: "anime girl with blue hair, large eyes, school uniform"
Output: "young woman with dyed blue hair, wearing a Japanese school uniform, natural skin texture, photographed in soft daylight..."
```

### B. Florence → Flux Prompt

```
Input: messy caption
Output: structured, clean, high-quality prompt
```

### C. Booru Tags → Natural Language

```
Input: "1girl, solo, big breasts, looking at viewer"
Output: "a confident woman posing and making eye contact with the camera..."
```

### D. Prompt Cleanup

* remove junk tokens
* dedupe words
* enforce structure

---

# 3. 🧩 ARCHITECTURE OVERVIEW

```
[Florence Caption Node]
        ↓
[Prompt Transmute Node]
        ↓
[Sampler Node]
```

Internally:

```
Input Text
  → Rewrite Profile (system prompt)
  → LLM Provider (API/local)
  → Output Cleaner
  → Final Prompt Output
```

---

# 4. 🧱 PLUGIN STRUCTURE

```
ComfyUI/custom_nodes/comfyui-prompt-transmute/

├── __init__.py
├── nodes.py
├── providers/
│   ├── base.py
│   ├── openai_compatible.py
│   ├── ollama.py
├── profiles/
│   ├── anime_to_photo.json
│   ├── booru_to_natural.json
│   ├── caption_to_flux.json
├── utils/
│   ├── cleaner.py
│   ├── request.py
├── config.json
├── requirements.txt
```

---

# 5. 🔌 NODE DEFINITIONS

## 5.1 MAIN NODE: `PromptTransmute`

### Inputs

| Name               | Type              | Description           |
| ------------------ | ----------------- | --------------------- |
| `input_text`       | STRING            | Raw prompt or caption |
| `profile`          | DROPDOWN          | Rewrite profile       |
| `provider_profile` | DROPDOWN          | LLM connection        |
| `model_override`   | STRING (optional) | Override model        |
| `temperature`      | FLOAT             | Default 0.2           |
| `max_tokens`       | INT               | Default 512           |
| `strict_mode`      | BOOL              | Enforce rules         |
| `output_format`    | DROPDOWN          | text / json           |

---

### Outputs

| Name           | Type   |
| -------------- | ------ |
| `prompt`       | STRING |
| `raw_response` | STRING |
| `debug`        | STRING |

---

# 6. 🔌 PROVIDER SYSTEM

## 6.1 ABSTRACT CLASS

```python
class LLMProvider:
    def generate(self, prompt, system_prompt, model, temperature, max_tokens):
        raise NotImplementedError
```

---

## 6.2 OPENAI-COMPATIBLE PROVIDER

Supports:

* OpenAI
* Grok (xAI)
* vLLM
* LM Studio
* your own endpoints

### Endpoint:

```
POST /v1/chat/completions
```

### Request:

```json
{
  "model": "MODEL_NAME",
  "messages": [
    {"role": "system", "content": "SYSTEM PROMPT"},
    {"role": "user", "content": "INPUT TEXT"}
  ],
  "temperature": 0.2,
  "max_tokens": 512
}
```

### Headers:

```
Authorization: Bearer API_KEY
Content-Type: application/json
```

---

## 6.3 OLLAMA PROVIDER

### Endpoint:

```
POST /api/generate
```

### Request:

```json
{
  "model": "qwen2.5:14b",
  "prompt": "SYSTEM + INPUT",
  "stream": false
}
```

---

# 7. ⚙️ CONFIG SYSTEM

## `config.json`

```json
{
  "profiles": [
    {
      "name": "Local Ollama",
      "type": "ollama",
      "base_url": "http://127.0.0.1:11434",
      "default_model": "qwen2.5:14b"
    },
    {
      "name": "OpenAI",
      "type": "openai_compatible",
      "base_url": "https://api.openai.com/v1",
      "api_key_env": "OPENAI_API_KEY",
      "default_model": "gpt-4.1-mini"
    },
    {
      "name": "Exclusv AI",
      "type": "openai_compatible",
      "base_url": "http://192.168.1.120:8000/v1",
      "api_key_env": "EXCLUSV_API_KEY",
      "default_model": "qwen3-14b"
    }
  ]
}
```

---

# 8. 🧠 REWRITE PROFILES

## Stored as JSON

---

## Example: `anime_to_photo.json`

```json
{
  "name": "Anime to Photoreal",
  "system_prompt": "Rewrite the input as a photorealistic image prompt. Remove all references to anime, drawing, cartoon, illustration. Convert features into realistic equivalents. Keep pose, clothing, mood, lighting. Output only the final prompt.",
  "banned_terms": [
    "anime",
    "cartoon",
    "illustration",
    "cel shading",
    "manga"
  ]
}
```

---

## Example: `caption_to_flux.json`

```json
{
  "name": "Caption to Flux",
  "system_prompt": "Convert the input into a structured high-quality Flux prompt. Focus on realism, lighting, composition, camera settings.",
  "structure": [
    "subject",
    "environment",
    "lighting",
    "camera",
    "style"
  ]
}
```

---

# 9. 🧼 PROMPT CLEANER

## `cleaner.py`

Functions:

### 1. Remove banned terms

```python
def remove_banned(text, banned_terms):
```

### 2. Deduplicate tokens

```python
def dedupe_words(text):
```

### 3. Normalize spacing

```python
def normalize(text):
```

### 4. Strip LLM junk

* remove:

  * "Here is the rewritten prompt:"
  * "Sure!"
  * markdown

---

# 10. 🔁 NODE EXECUTION FLOW

```python
def execute():
    profile = load_profile()
    provider = load_provider()

    system_prompt = profile["system_prompt"]
    input_text = inputs["input_text"]

    response = provider.generate(
        prompt=input_text,
        system_prompt=system_prompt,
        model=model_override or default_model,
        temperature=temperature,
        max_tokens=max_tokens
    )

    cleaned = clean_output(response)

    return cleaned
```

---

# 11. ⚡ PERFORMANCE REQUIREMENTS

* timeout: 10s default
* fail gracefully if LLM fails
* return original input if error

---

# 12. 🧪 DEBUG OUTPUT

Return:

```
{
  "provider": "ollama",
  "model": "qwen2.5:14b",
  "latency_ms": 820,
  "tokens_used": 120
}
```

---

# 13. 🔐 SECURITY

* API keys from env only
* never stored in workflow JSON
* mask in UI

---

# 14. 🎛️ UI / UX REQUIREMENTS

### Node UI must have:

* clean dropdowns
* no manual JSON typing
* sane defaults

---

# 15. 🧠 FUTURE FEATURES (NOT V1)

* batch mode
* multi-pass rewrite
* structured JSON outputs
* negative prompt generator
* LoRA-aware rewriting
* personality styles (NSFW, editorial, cinematic)

---

# 16. 🧪 TEST CASES

### Test 1

Input:

```
anime girl with big eyes and blue hair
```

Output must:

* NOT contain "anime"
* NOT contain "cartoon"
* be realistic

---

### Test 2

Input:

```
1girl, solo, big breasts
```

Output:

* readable sentence
* no tag format

---

### Test 3

LLM offline:

* returns original input
* logs error

---

# 17. 🚀 DEFINITION OF DONE

* plugin loads in ComfyUI
* node appears
* can connect to:

  * Ollama
  * OpenAI-compatible endpoint
* rewrite works
* outputs clean prompt
* no crashes
* no dev questions 😄

---

# FINAL NOTE TO DEV

This is not a chatbot.

This is a **deterministic prompt transformation engine**.

If it starts acting like ChatGPT writing essays, you failed.

---

If you want, next step I can:

* write the actual `nodes.py`
* or give you a working MVP in one file you can drop straight into ComfyUI

This thing is honestly gonna be cracked once it’s wired into your Florence → Flux pipeline 😏
