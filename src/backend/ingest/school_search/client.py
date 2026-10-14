from __future__ import annotations

import html
import os
import random
import re
import urllib.error
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date

from ...normalization import clean_text
from ..coa.table import parse_coa_date

APP_BASE_URL = "https://app.coacrna.catconsult.biz"


@dataclass(frozen=True)
class ResultCard:
    school_search_id: str
    program_name: str
    detail_action_rel: str
    address_raw: str
    city: str
    state: str
    postal_code: str | None
    accreditation_status: str
    dlr_raw: str
    dlr_date: date | None
    nrd_raw: str
    nrd_date: date | None


@dataclass(frozen=True)
class DegreeOption:
    title: str
    sections: dict[str, dict[str, str]]


@dataclass(frozen=True)
class LabelValue:
    label: str
    value: str


@dataclass(frozen=True)
class DetailRecord:
    school_search_id: str
    program_name: str
    address_raw: str
    phone_raw: str | None
    website_url: str | None
    email: str | None
    accreditation_status: str | None
    dlr_raw: str | None
    dlr_date: date | None
    nrd_raw: str | None
    nrd_date: date | None
    detail_items: list[LabelValue]
    contact_items: list[LabelValue]
    contacts: dict[str, str]
    program_highlights_raw: str | None
    degree_options: list[DegreeOption]
    raw_html: str


def _strip_tags(value: str) -> str:
    no_br = re.sub(r"<br\s*/?>", "\n", value, flags=re.IGNORECASE)
    no_tags = re.sub(r"<[^>]+>", "", no_br)
    return html.unescape(no_tags)


def _clean_multiline(value: str) -> str:
    text_value = _strip_tags(value).replace("\r", "\n")
    lines = [clean_text(line) for line in text_value.split("\n")]
    return "\n".join(line for line in lines if line)


def _clean_inline(value: str) -> str:
    return clean_text(_strip_tags(value))


def _extract_label_pairs(fragment: str) -> list[LabelValue]:
    pairs: list[LabelValue] = []
    paragraphs = re.findall(r"<p[^>]*>(.*?)</p>", fragment, flags=re.IGNORECASE | re.DOTALL)
    for paragraph in paragraphs:
        bold_matches = list(
            re.finditer(r"<b>\s*(.*?)\s*</b>\s*", paragraph, flags=re.IGNORECASE | re.DOTALL)
        )
        if not bold_matches:
            continue
        for idx, match in enumerate(bold_matches):
            label = _clean_inline(match.group(1)).rstrip(":")
            value_start = match.end()
            value_end = bold_matches[idx + 1].start() if idx + 1 < len(bold_matches) else len(paragraph)
            value = _clean_inline(paragraph[value_start:value_end])
            if label:
                pairs.append(LabelValue(label=label, value=value))
    return pairs


def parse_result_cards(results_html: str) -> list[ResultCard]:
    cards: list[ResultCard] = []
    for block_match in re.finditer(
        r"<div class=\"result\">(.*?)</div>\s*(?=<div class=\"result\">|<div class=\"button-group last\">|</body>)",
        results_html,
        flags=re.IGNORECASE | re.DOTALL,
    ):
        block = block_match.group(1)
        school_id_match = re.search(r'name="schoolID"\s+value="([^"]+)"', block, flags=re.IGNORECASE)
        name_match = re.search(r"submitDetailsForm\(this\)\">(.*?)</a>", block, flags=re.IGNORECASE | re.DOTALL)
        detail_action_match = re.search(
            r"<form\s+action='([^']*/SchoolSearch/SchoolSearchDetails)'\s+method=\"post\">",
            block,
            flags=re.IGNORECASE,
        )
        paragraphs = re.findall(r"<p>(.*?)</p>", block, flags=re.IGNORECASE | re.DOTALL)
        if not school_id_match or not name_match or not detail_action_match or len(paragraphs) < 2:
            continue

        school_search_id = clean_text(school_id_match.group(1))
        program_name = _clean_inline(name_match.group(1))
        address_raw = _clean_multiline(paragraphs[0])
        summary = _clean_multiline(paragraphs[1])

        status_match = re.search(r"Accreditation Status:\s*(.+)", summary, flags=re.IGNORECASE)
        dlr_match = re.search(r"Date Of Last Review:\s*(.+)", summary, flags=re.IGNORECASE)
        nrd_match = re.search(r"Date Of Next Review:\s*(.+)", summary, flags=re.IGNORECASE)

        accreditation_status = clean_text(status_match.group(1)) if status_match else ""
        dlr_raw = clean_text(dlr_match.group(1)) if dlr_match else ""
        nrd_raw = clean_text(nrd_match.group(1)) if nrd_match else ""

        city = "Unknown"
        state = "NA"
        postal_code: str | None = None
        lines = [line for line in address_raw.split("\n") if line]
        if lines:
            city_state_zip = lines[-1]
            m = re.search(r"^(.*?),\s*([A-Z]{2})\s+([A-Za-z0-9\-]+)$", city_state_zip)
            if m:
                city = clean_text(m.group(1))
                state = clean_text(m.group(2))
                postal_code = clean_text(m.group(3))

        cards.append(
            ResultCard(
                school_search_id=school_search_id,
                program_name=program_name,
                detail_action_rel=detail_action_match.group(1),
                address_raw=address_raw,
                city=city,
                state=state,
                postal_code=postal_code,
                accreditation_status=accreditation_status,
                dlr_raw=dlr_raw,
                dlr_date=parse_coa_date(dlr_raw),
                nrd_raw=nrd_raw,
                nrd_date=parse_coa_date(nrd_raw),
            )
        )
    return cards


def _parse_degree_options(degrees_block: str) -> list[DegreeOption]:
    options: list[DegreeOption] = []
    title_matches = list(re.finditer(r"<h4>(.*?)</h4>", degrees_block, flags=re.IGNORECASE | re.DOTALL))
    for idx, title_match in enumerate(title_matches):
        title = _clean_inline(title_match.group(1))
        start = title_match.end()
        end = title_matches[idx + 1].start() if idx + 1 < len(title_matches) else len(degrees_block)
        chunk = degrees_block[start:end]

        sections: dict[str, dict[str, str]] = {}
        for ul_match in re.finditer(
            r"<ul class=\"list-group list-group-flush\">(.*?)</ul>",
            chunk,
            flags=re.IGNORECASE | re.DOTALL,
        ):
            ul_body = ul_match.group(1)
            section_title_match = re.search(
                r"<li class=\"list-group-item active\">(.*?)</li>",
                ul_body,
                flags=re.IGNORECASE | re.DOTALL,
            )
            if not section_title_match:
                continue
            section_title = _clean_inline(section_title_match.group(1))
            section_items: dict[str, str] = {}
            for item_match in re.finditer(
                r"<li class=\"list-group-item\">(.*?)</li>",
                ul_body,
                flags=re.IGNORECASE | re.DOTALL,
            ):
                item = item_match.group(1)
                label_match = re.search(r"<b>(.*?)</b>\s*(.*)", item, flags=re.IGNORECASE | re.DOTALL)
                if not label_match:
                    continue
                label = _clean_inline(label_match.group(1)).rstrip(":")
                value = _clean_inline(label_match.group(2))
                section_items[label] = value
            sections[section_title] = section_items
        options.append(DegreeOption(title=title, sections=sections))
    return options


def parse_detail_record(detail_html: str, school_search_id: str) -> DetailRecord:
    if "Oops! Something has gone wrong" in detail_html:
        raise RuntimeError("detail page returned oops")

    title_match = re.search(
        r"<div class=\"crna-search-title\">\s*<h5>(.*?)</h5>",
        detail_html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not title_match:
        raise RuntimeError("detail title not found")
    program_name = _clean_inline(title_match.group(1))

    blocks: dict[str, str] = {}
    for match in re.finditer(
        r"<div class=\"info-block\">(.*?)</div>",
        detail_html,
        flags=re.IGNORECASE | re.DOTALL,
    ):
        body = match.group(1)
        t = re.search(r"<h5>(.*?)</h5>", body, flags=re.IGNORECASE | re.DOTALL)
        if t:
            blocks[_clean_inline(t.group(1))] = body

    details_block = blocks.get("Details", "")
    contacts_block = blocks.get("Contacts", "")
    highlights_block = blocks.get("Program Highlights", "")
    degrees_block = blocks.get("Degrees", "")

    detail_paragraphs = re.findall(r"<p>(.*?)</p>", details_block, flags=re.IGNORECASE | re.DOTALL)
    address_raw = _clean_multiline(detail_paragraphs[0]) if detail_paragraphs else ""
    detail_items = _extract_label_pairs(details_block)
    detail_pairs = {item.label: item.value for item in detail_items}
    contact_items = _extract_label_pairs(contacts_block)
    contacts_pairs = {item.label: item.value for item in contact_items}

    highlights_paragraphs = re.findall(r"<p>(.*?)</p>", highlights_block, flags=re.IGNORECASE | re.DOTALL)
    program_highlights_raw = (
        "\n\n".join(_clean_inline(paragraph) for paragraph in highlights_paragraphs if _clean_inline(paragraph))
        if highlights_paragraphs
        else None
    )

    dlr_raw = detail_pairs.get("Date of Last Review")
    nrd_raw = detail_pairs.get("Date of Next Review")
    degree_options = _parse_degree_options(degrees_block)

    return DetailRecord(
        school_search_id=school_search_id,
        program_name=program_name,
        address_raw=address_raw,
        phone_raw=detail_pairs.get("Phone"),
        website_url=detail_pairs.get("Website"),
        email=detail_pairs.get("Email"),
        accreditation_status=detail_pairs.get("Accreditation Status"),
        dlr_raw=dlr_raw,
        dlr_date=parse_coa_date(dlr_raw or ""),
        nrd_raw=nrd_raw,
        nrd_date=parse_coa_date(nrd_raw or ""),
        detail_items=detail_items,
        contact_items=contact_items,
        contacts=contacts_pairs,
        program_highlights_raw=program_highlights_raw,
        degree_options=degree_options,
        raw_html=detail_html,
    )


class SchoolSearchClient:
    def __init__(self) -> None:
        self.request_delay_sec = float(os.getenv("CRNA_SCHOOL_SEARCH_REQUEST_DELAY_SEC", "0.25"))
        self.max_attempts = int(os.getenv("CRNA_SCHOOL_SEARCH_MAX_ATTEMPTS", "4"))
        self.backoff_sec = float(os.getenv("CRNA_SCHOOL_SEARCH_BACKOFF_SEC", "0.6"))
        self._last_request_at = 0.0

    def _throttle(self) -> None:
        now = time.monotonic()
        wait_for = self.request_delay_sec - (now - self._last_request_at)
        if wait_for > 0:
            time.sleep(wait_for)
        self._last_request_at = time.monotonic()

    def _request_text(self, opener: urllib.request.OpenerDirector, request: urllib.request.Request) -> str:
        last_error: OSError | None = None
        for attempt in range(self.max_attempts):
            self._throttle()
            try:
                with opener.open(request, timeout=30) as resp:
                    return resp.read().decode("utf-8", errors="ignore")
            except (urllib.error.URLError, TimeoutError) as exc:
                last_error = exc
                if attempt == self.max_attempts - 1:
                    break
                sleep_for = self.backoff_sec * (2**attempt) + random.uniform(0, 0.3)
                time.sleep(sleep_for)
        raise RuntimeError(f"request failed after retries: {last_error}") from last_error

    @staticmethod
    def new_session() -> urllib.request.OpenerDirector:
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        opener.addheaders = [("User-Agent", "Mozilla/5.0")]
        return opener

    def fetch_root_and_action(self, opener: urllib.request.OpenerDirector) -> tuple[str, str]:
        req = urllib.request.Request(APP_BASE_URL + "/")
        root_html = self._request_text(opener, req)
        action_match = re.search(
            r"<form[^>]*id=\"searchForm\"[^>]*action='([^']+)'",
            root_html,
            flags=re.IGNORECASE,
        )
        if not action_match:
            raise RuntimeError("searchForm action not found")
        action_url = urllib.parse.urljoin(APP_BASE_URL, action_match.group(1))
        return root_html, action_url

    @staticmethod
    def extract_state_values(root_html: str) -> list[str]:
        select_match = re.search(
            r"<select[^>]*id=\"LocationState\"[^>]*>(.*?)</select>",
            root_html,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if not select_match:
            return []
        values = re.findall(r"<option[^>]*value=\"([^\"]*)\"", select_match.group(1), flags=re.IGNORECASE)
        return [x for x in values if x != ""]

    def search_results_html(
        self,
        opener: urllib.request.OpenerDirector,
        action_url: str,
        location_state: str,
        program_name: str = "",
    ) -> str:
        payload = {
            "ProgramName": program_name,
            "DegreeType": "0",
            "LocationState": location_state,
            "MinimumGPADropdown": "False",
            "MinimumGREMATDropdown": "False",
            "MinimumGPA": "",
            "MinimumGREMAT": "",
            "ProgramDuration": "0",
            "DistanceEducation": "0",
            "FullTimePartTime": "0",
            "ApplicationDeadline": "0",
        }
        req = urllib.request.Request(
            action_url,
            data=urllib.parse.urlencode(payload).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        return self._request_text(opener, req)

    def submit_detail_html(
        self,
        opener: urllib.request.OpenerDirector,
        detail_action_rel: str,
        school_search_id: str,
    ) -> str:
        detail_action = urllib.parse.urljoin(APP_BASE_URL, detail_action_rel)
        req = urllib.request.Request(
            detail_action,
            data=urllib.parse.urlencode({"schoolID": school_search_id}).encode("utf-8"),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        return self._request_text(opener, req)

    def search_cards(self, location_state: str, program_name: str = "") -> tuple[urllib.request.OpenerDirector, list[ResultCard]]:
        opener = self.new_session()
        _, action = self.fetch_root_and_action(opener)
        html_text = self.search_results_html(opener, action, location_state=location_state, program_name=program_name)
        return opener, parse_result_cards(html_text)
