from __future__ import annotations

import base64
from pathlib import Path

from backend.ingest.site_data.source_files import maybe_store_source_file


def test_maybe_store_source_file_writes_pdf_and_returns_metadata(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("SITE_DATA_ASSET_ROOT", str(tmp_path))
    monkeypatch.setenv("SITE_DATA_ASSET_URL_PREFIX", "/assets/site-source-files")

    pdf_bytes = b"%PDF-1.4 sample pdf bytes"
    raw_html = base64.b64encode(pdf_bytes).decode("ascii")

    meta = maybe_store_source_file(
        program_id="program-123",
        page_url="https://example.edu/files/tuition schedule.pdf",
        content_type="application/pdf",
        raw_html=raw_html,
    )

    assert meta is not None
    assert meta.source_file_url.startswith("/assets/site-source-files/program-123/")
    stored_path = tmp_path / Path(meta.source_file_path)
    assert stored_path.read_bytes() == pdf_bytes


def test_maybe_store_source_file_returns_none_for_non_pdf(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("SITE_DATA_ASSET_ROOT", str(tmp_path))
    monkeypatch.setenv("SITE_DATA_ASSET_URL_PREFIX", "/assets/site-source-files")

    meta = maybe_store_source_file(
        program_id="program-123",
        page_url="https://example.edu/page",
        content_type="text/html",
        raw_html="<html></html>",
    )

    assert meta is None
