from __future__ import annotations

import re
from typing import Iterable


JUNK_PREFIXES = [
    "Here is the rewritten prompt:",
    "Here is your rewritten prompt:",
    "Sure!",
    "Absolutely!",
]


def strip_markdown(text: str) -> str:
    text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text.strip())
    text = re.sub(r"\s*```$", "", text)
    text = text.replace("**", "")
    return text


def strip_llm_junk(text: str) -> str:
    out = text.strip()
    for prefix in JUNK_PREFIXES:
        if out.lower().startswith(prefix.lower()):
            out = out[len(prefix) :].strip()
    return strip_markdown(out)


def remove_banned(text: str, banned_terms: Iterable[str]) -> str:
    out = text
    for term in banned_terms:
        pattern = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)
        out = pattern.sub("", out)
    return out


def dedupe_words(text: str) -> str:
    tokens = re.split(r"(\s+)", text)
    seen = set()
    out_tokens = []
    for token in tokens:
        key = token.strip(" ,.;:").lower()
        if not key or token.isspace():
            out_tokens.append(token)
            continue
        if key in seen:
            continue
        seen.add(key)
        out_tokens.append(token)
    return "".join(out_tokens)


def normalize(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+,", ",", text)
    text = re.sub(r",\s*,+", ", ", text)
    return text.strip(" ,\n\t")


def clean_output(text: str, banned_terms: Iterable[str]) -> str:
    out = strip_llm_junk(text)
    out = remove_banned(out, banned_terms)
    out = dedupe_words(out)
    return normalize(out)
