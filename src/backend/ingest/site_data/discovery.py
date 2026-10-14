from __future__ import annotations

from dataclasses import dataclass
import base64
from html.parser import HTMLParser
import re
import subprocess
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
import urllib.request


USER_AGENT = "crna-schools-school-site/0.1 (+https://www.coacrna.org/)"
BLOCK_TAGS = {"p", "div", "section", "article", "li", "ul", "ol", "tr", "table", "br", "h1", "h2", "h3", "h4", "h5", "h6"}


@dataclass(frozen=True)
class DiscoveredLink:
    url: str
    link_text: str


@dataclass(frozen=True)
class ParsedDocument:
    title: str
    normalized_text: str
    links: list[DiscoveredLink]


@dataclass(frozen=True)
class FetchResult:
    requested_url: str
    final_url: str
    http_status: int
    content_type: str | None
    title: str
    raw_html: str | None
    normalized_text: str
    links: list[DiscoveredLink]


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._title_parts: list[str] = []
        self._text_parts: list[str] = []
        self._current_href: str | None = None
        self._current_link_text: list[str] = []
        self._links: list[DiscoveredLink] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs) -> None:  # type: ignore[no-untyped-def]
        tag = tag.lower()
        attrs_map = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag == "a":
            self._current_href = attrs_map.get("href")
            self._current_link_text = []
        if tag in BLOCK_TAGS:
            self._text_parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        lowered = tag.lower()
        if lowered == "title":
            self._in_title = False
        if lowered == "a":
            href = (self._current_href or "").strip()
            if href:
                text = _normalize_block_text("".join(self._current_link_text))
                self._links.append(DiscoveredLink(url=href, link_text=text))
            self._current_href = None
            self._current_link_text = []
        if lowered in BLOCK_TAGS:
            self._text_parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)
        if self._current_href is not None:
            self._current_link_text.append(data)
        self._text_parts.append(data)

    def build(self, base_url: str) -> ParsedDocument:
        links: list[DiscoveredLink] = []
        seen_urls: set[str] = set()
        for item in self._links:
            absolute = urljoin(base_url, item.url)
            if absolute in seen_urls:
                continue
            seen_urls.add(absolute)
            links.append(DiscoveredLink(url=absolute, link_text=item.link_text))
        return ParsedDocument(
            title=_normalize_block_text("".join(self._title_parts)),
            normalized_text=_normalize_document_text("".join(self._text_parts)),
            links=links,
        )


def fetch_page(url: str, *, timeout: int = 30) -> FetchResult:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            content_type = response.headers.get_content_type() if response.headers else None
            final_url = response.geturl()
            status = int(getattr(response, "status", 200))
    except HTTPError as exc:
        body = exc.read()
        content_type = exc.headers.get_content_type() if exc.headers else None
        final_url = exc.geturl()
        status = int(exc.code)
    except URLError:
        raise

    raw_html = body.decode("utf-8", errors="ignore")
    if content_type and "html" not in content_type.lower():
        normalized_text = ""
        if "pdf" in content_type.lower():
            normalized_text = _extract_pdf_text(body)
            raw_html = base64.b64encode(body).decode("ascii")
        else:
            raw_html = base64.b64encode(body).decode("ascii")
        return FetchResult(
            requested_url=url,
            final_url=final_url,
            http_status=status,
            content_type=content_type,
            title="",
            raw_html=raw_html,
            normalized_text=normalized_text,
            links=[],
        )

    parsed = parse_html_document(final_url, raw_html)
    return FetchResult(
        requested_url=url,
        final_url=final_url,
        http_status=status,
        content_type=content_type,
        title=parsed.title,
        raw_html=raw_html,
        normalized_text=parsed.normalized_text,
        links=parsed.links,
    )


def parse_html_document(base_url: str, html_text: str) -> ParsedDocument:
    parser = _PageParser()
    parser.feed(html_text)
    return parser.build(base_url)


def _normalize_block_text(value: str) -> str:
    value = value.replace("\xa0", " ").replace("\r", " ")
    return re.sub(r"\s+", " ", value).strip()


def _normalize_document_text(value: str) -> str:
    value = value.replace("\xa0", " ").replace("\r", "\n")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    lines = [line.strip() for line in value.splitlines()]
    return "\n".join(line for line in lines if line)


def _extract_pdf_text(body: bytes) -> str:
    try:
        proc = subprocess.run(
            ["pdftotext", "-layout", "-", "-"],
            input=body,
            capture_output=True,
            check=False,
        )
    except OSError:
        return ""

    if proc.returncode != 0:
        return ""

    return _normalize_document_text(proc.stdout.decode("utf-8", errors="ignore"))
