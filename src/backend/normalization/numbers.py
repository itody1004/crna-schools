from __future__ import annotations

import re

from .text import clean_text


def parse_int(value: str | None) -> int | None:
    text = clean_text(value)
    if not text:
        return None
    text = text.replace("$", "").replace(",", "")
    if re.fullmatch(r"\d+", text):
        return int(text)
    return None


def parse_float(value: str | None) -> float | None:
    text = clean_text(value)
    if not text:
        return None
    match = re.search(r"\d+(?:\.\d+)?", text)
    if not match:
        return None
    return float(match.group(0))
