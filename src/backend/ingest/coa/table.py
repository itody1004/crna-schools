from __future__ import annotations

import re
import unicodedata
import urllib.parse
from collections import Counter
from dataclasses import dataclass
from datetime import date
from html.parser import HTMLParser

from ...normalization import clean_text

COA_TABLE_URL = (
    "https://www.coacrna.org/programs-fellowships/"
    "accredited-programs-next-and-last-review-dates-and-last-accreditation-decisions/"
)


@dataclass(frozen=True)
class COARow:
    coa_program_name: str
    coa_program_name_norm: str
    dlr_raw: str
    dlr_date: date | None
    nrd_raw: str
    nrd_date: date | None
    decision: str
    decision_pdf_url: str
    closure_effective_raw: str | None
    closure_effective_date: date | None


def _ascii_fold(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return normalized.encode("ascii", "ignore").decode("ascii")


def _normalize_program_name(value: str) -> str:
    text_value = clean_text(value).replace("\u200b", " ")
    text_value = text_value.lstrip("*").strip()
    return re.sub(r"\s+", " ", text_value)


def _extract_closure_annotation(program_name: str) -> tuple[str, str | None, date | None]:
    match = re.search(r"\((Voluntary Program Closure[^)]*)\)\s*$", program_name, flags=re.IGNORECASE)
    if not match:
        return program_name, None, None

    closure_raw = clean_text(match.group(1))
    cleaned_name = clean_text(program_name[: match.start()]).rstrip("* ").strip()
    closure_date_token = clean_text(re.sub(r"^Voluntary Program Closure\s*", "", closure_raw, flags=re.IGNORECASE))
    closure_date = parse_coa_date(closure_date_token)
    return cleaned_name, closure_raw, closure_date


def program_name_norm(value: str) -> str:
    base = _ascii_fold(_normalize_program_name(value)).lower()
    return re.sub(r"[^a-z0-9]+", "", base)


def name_norm_variants(value: str) -> set[str]:
    raw = value.strip()
    variants: set[str] = set()
    if not raw:
        return variants

    def _add(candidate: str) -> None:
        norm = program_name_norm(candidate)
        if norm:
            variants.add(norm)

    _add(raw)

    stripped_prefix = re.sub(r"^[^-\u2013]+[-\u2013]\s*", "", raw)
    if stripped_prefix and stripped_prefix != raw:
        _add(stripped_prefix)

    stripped_suffix = re.sub(r",\s*[^,]+,\s*[A-Z]{2}\s*$", "", raw)
    if stripped_suffix and stripped_suffix != raw:
        _add(stripped_suffix)

    return variants


def parse_coa_date(value: str) -> date | None:
    text_value = clean_text(value).replace("\u200b", "").replace("\ufeff", "").strip()
    text_value = re.sub(r"/{2,}", "/", text_value)
    if not text_value:
        return None

    mdy = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text_value)
    if mdy:
        month, day, year = int(mdy.group(1)), int(mdy.group(2)), int(mdy.group(3))
        if 1 <= month <= 12 and 1 <= day <= 31:
            try:
                return date(year, month, day)
            except ValueError:
                return None

    my = re.fullmatch(r"(\d{1,2})/(\d{4})", text_value)
    if my:
        month, year = int(my.group(1)), int(my.group(2))
        if 1 <= month <= 12:
            return date(year, month, 1)

    month_name = re.fullmatch(r"([A-Za-z]{3,9}),?\s+(\d{4})", text_value)
    if month_name:
        month_token = month_name.group(1).lower()
        month_map = {
            "jan": 1,
            "january": 1,
            "feb": 2,
            "february": 2,
            "mar": 3,
            "march": 3,
            "apr": 4,
            "april": 4,
            "may": 5,
            "jun": 6,
            "june": 6,
            "jul": 7,
            "july": 7,
            "aug": 8,
            "august": 8,
            "sep": 9,
            "sept": 9,
            "september": 9,
            "oct": 10,
            "october": 10,
            "nov": 11,
            "november": 11,
            "dec": 12,
            "december": 12,
        }.get(month_token)
        if month_map:
            return date(int(month_name.group(2)), month_map, 1)
    return None


class _TDParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_td = False
        self.current: list[str] = []
        self.cells: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "td":
            self.in_td = True
            self.current = []

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "td" and self.in_td:
            self.in_td = False
            raw = "".join(self.current)
            value = clean_text(raw.replace("\u00a0", " "))
            self.cells.append(value)

    def handle_data(self, data: str) -> None:
        if self.in_td:
            self.current.append(data)


def parse_coa_rows_from_html(html_text: str, source_url: str = COA_TABLE_URL) -> list[COARow]:
    tbody_match = re.search(r"<tbody>(.*?)</tbody>", html_text, re.IGNORECASE | re.DOTALL)
    if not tbody_match:
        return []

    row_chunks = re.findall(r"<tr\b.*?</tr>", tbody_match.group(1), re.IGNORECASE | re.DOTALL)
    rows: list[COARow] = []
    for chunk in row_chunks:
        parser = _TDParser()
        parser.feed(chunk)
        if len(parser.cells) < 4:
            continue

        links = re.findall(r'<a[^>]*href="([^"]+)"', chunk, re.IGNORECASE)
        decision_pdf_url = urllib.parse.urljoin(source_url, links[0]) if links else source_url

        program_name_cell = _normalize_program_name(parser.cells[0])
        program_name, closure_effective_raw, closure_effective_date = _extract_closure_annotation(
            program_name_cell
        )
        nrd_raw = clean_text(parser.cells[1])
        dlr_raw = clean_text(parser.cells[2])
        decision = clean_text(parser.cells[3])
        rows.append(
            COARow(
                coa_program_name=program_name,
                coa_program_name_norm=program_name_norm(program_name),
                dlr_raw=dlr_raw,
                dlr_date=parse_coa_date(dlr_raw),
                nrd_raw=nrd_raw,
                nrd_date=parse_coa_date(nrd_raw),
                decision=decision,
                decision_pdf_url=decision_pdf_url,
                closure_effective_raw=closure_effective_raw,
                closure_effective_date=closure_effective_date,
            )
        )
    return rows


def dedupe_coa_rows(rows: list[COARow]) -> tuple[list[COARow], dict[str, int]]:
    selected: dict[str, COARow] = {}
    norm_counter = Counter(row.coa_program_name_norm for row in rows)

    for row in rows:
        current = selected.get(row.coa_program_name_norm)
        if current is None:
            selected[row.coa_program_name_norm] = row
            continue
        current_key = (
            current.dlr_date or date.min,
            current.nrd_date or date.min,
            current.dlr_raw,
            current.nrd_raw,
        )
        new_key = (
            row.dlr_date or date.min,
            row.nrd_date or date.min,
            row.dlr_raw,
            row.nrd_raw,
        )
        if new_key > current_key:
            selected[row.coa_program_name_norm] = row

    duplicates = {norm: count for norm, count in norm_counter.items() if count > 1}
    return sorted(selected.values(), key=lambda x: x.coa_program_name_norm), duplicates


def extract_city_state(program_name: str) -> tuple[str, str]:
    match = re.search(r",\s*([^,]+),\s*([A-Z]{2})\s*$", program_name)
    if not match:
        return "Unknown", "NA"
    city = clean_text(match.group(1))
    state = clean_text(match.group(2))
    return city or "Unknown", state or "NA"
