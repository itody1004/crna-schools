from __future__ import annotations

from urllib.parse import urlsplit, urlunsplit


PAGE_TYPES: tuple[str, ...] = (
    "main_program",
    "admissions",
    "apply",
    "tuition",
    "curriculum",
    "faq",
    "outcomes",
    "clinical",
    "faculty",
    "other",
)

POSITIVE_KEYWORDS: tuple[str, ...] = (
    "anesthesia",
    "anesthesiology",
    "nurse-anesthesia",
    "nurse anesthesiology",
    "crna",
    "admission",
    "admissions",
    "apply",
    "application",
    "deadline",
    "tuition",
    "cost",
    "fees",
    "curriculum",
    "plan of study",
    "faq",
    "outcomes",
    "clinical",
    "faculty",
    "program",
)

NEGATIVE_KEYWORDS: tuple[str, ...] = (
    "news",
    "event",
    "calendar",
    "donate",
    "alumni",
    "library",
    "athletics",
    "giving",
    "privacy",
    "terms",
    "accessibility",
    "facebook",
    "instagram",
    "linkedin",
    "twitter",
    "youtube",
)


def normalize_seed_url(url: str | None) -> str | None:
    raw = (url or "").strip()
    if not raw:
        return None
    if "://" not in raw:
        raw = f"https://{raw}"
    split = urlsplit(raw)
    if split.scheme not in {"http", "https"}:
        return None
    netloc = (split.netloc or "").strip().lower()
    path = split.path or "/"
    return urlunsplit((split.scheme.lower(), netloc, path, split.query, ""))


def canonical_host(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def same_domain(seed_url: str, candidate_url: str) -> bool:
    return canonical_host(seed_url) == canonical_host(candidate_url)


def infer_page_type(
    *,
    page_url: str,
    title: str | None = None,
    link_text: str | None = None,
) -> str:
    haystack = " ".join(filter(None, [page_url.lower(), (title or "").lower(), (link_text or "").lower()]))
    if any(token in haystack for token in ("admission", "admissions", "requirements", "requirement")):
        return "admissions"
    if any(token in haystack for token in ("apply", "application")):
        return "apply"
    if any(token in haystack for token in ("tuition", "cost", "fees")):
        return "tuition"
    if any(token in haystack for token in ("curriculum", "plan-of-study", "plan of study", "course-sequence")):
        return "curriculum"
    if "faq" in haystack or "frequently asked" in haystack:
        return "faq"
    if any(token in haystack for token in ("outcomes", "pass rate", "attrition", "employment")):
        return "outcomes"
    if any(token in haystack for token in ("clinical", "rotation", "rotations")):
        return "clinical"
    if any(token in haystack for token in ("faculty", "staff", "director")):
        return "faculty"
    if any(token in haystack for token in ("nurse anesthesia", "anesthesiology", "crna", "program")):
        return "main_program"
    return "other"


def should_follow_discovered_url(
    *,
    seed_url: str,
    candidate_url: str,
    link_text: str,
    depth: int,
    max_depth: int,
) -> bool:
    if depth >= max_depth:
        return False
    normalized = normalize_seed_url(candidate_url)
    if not normalized:
        return False
    split = urlsplit(normalized)
    if split.scheme not in {"http", "https"}:
        return False
    if not same_domain(seed_url, normalized):
        return False

    haystack = " ".join(filter(None, [normalized.lower(), link_text.lower()]))
    if any(token in haystack for token in NEGATIVE_KEYWORDS):
        return False
    if not any(token in haystack for token in POSITIVE_KEYWORDS):
        return False
    return True

