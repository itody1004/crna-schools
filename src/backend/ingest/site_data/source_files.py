from __future__ import annotations

import base64
import hashlib
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from ...config import _read_site_data_asset_root, _read_site_data_asset_url_prefix


@dataclass(frozen=True)
class SourceFileMetadata:
    source_file_path: str
    source_file_url: str
    source_file_sha256: str


def maybe_store_source_file(
    *,
    program_id: str,
    page_url: str,
    content_type: str | None,
    raw_html: str | None,
    asset_root: str | None = None,
    asset_url_prefix: str | None = None,
) -> SourceFileMetadata | None:
    if not raw_html or not _is_pdf_source(page_url=page_url, content_type=content_type):
        return None

    file_bytes = _decode_pdf_bytes(raw_html)
    if not file_bytes:
        return None

    root = Path(asset_root or _read_site_data_asset_root())
    prefix = (asset_url_prefix or _read_site_data_asset_url_prefix()).rstrip("/")
    sha256 = hashlib.sha256(file_bytes).hexdigest()
    safe_name = _safe_filename(page_url=page_url, content_type=content_type, sha256=sha256)
    relative_path = Path(program_id) / sha256[:2] / safe_name
    absolute_path = root / relative_path
    absolute_path.parent.mkdir(parents=True, exist_ok=True)
    if not absolute_path.exists():
        absolute_path.write_bytes(file_bytes)

    return SourceFileMetadata(
        source_file_path=relative_path.as_posix(),
        source_file_url=f"{prefix}/{relative_path.as_posix()}",
        source_file_sha256=sha256,
    )


def _is_pdf_source(*, page_url: str, content_type: str | None) -> bool:
    if content_type is not None:
        return "pdf" in content_type.lower()
    return urlsplit(page_url).path.lower().endswith(".pdf")


def _decode_pdf_bytes(raw_html: str) -> bytes | None:
    try:
        return base64.b64decode(raw_html, validate=False)
    except Exception:
        return None


def _safe_filename(*, page_url: str, content_type: str | None, sha256: str) -> str:
    path_name = Path(unquote(urlsplit(page_url).path)).name.strip()
    if not path_name:
        path_name = f"{sha256}.pdf"

    if not Path(path_name).suffix and content_type and "pdf" in content_type.lower():
        path_name = f"{path_name}.pdf"

    sanitized = re.sub(r"[^A-Za-z0-9._-]+", "-", path_name).strip("-._")
    if not sanitized:
        sanitized = f"{sha256}.pdf"
    if not sanitized.lower().endswith(".pdf"):
        sanitized = f"{sanitized}.pdf"
    return f"{sha256}-{sanitized}"
