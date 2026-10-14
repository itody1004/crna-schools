from __future__ import annotations

import re
import unicodedata


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    normalized = value
    for token in ("\u200b", "\u200f", "\ufeff"):
        normalized = normalized.replace(token, " ")
    return re.sub(r"\s+", " ", normalized.strip())


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return value or "unknown"
