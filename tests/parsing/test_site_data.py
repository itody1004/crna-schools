from __future__ import annotations

import base64

from backend.ingest.site_data.discovery import fetch_page, parse_html_document
from backend.ingest.site_data.extraction import extract_site_data_candidates
from backend.ingest.site_data.rules import infer_page_type, normalize_seed_url, should_follow_discovered_url


def test_normalize_seed_url_adds_scheme_and_drops_fragment() -> None:
    assert normalize_seed_url("www.example.edu/program#section") == "https://www.example.edu/program"


def test_infer_page_type_prefers_specific_admissions_and_tuition_pages() -> None:
    assert infer_page_type(page_url="https://example.edu/program/admissions") == "admissions"
    assert infer_page_type(page_url="https://example.edu/program/tuition-and-fees") == "tuition"
    assert infer_page_type(page_url="https://example.edu/program/plan-of-study") == "curriculum"


def test_should_follow_discovered_url_filters_external_and_irrelevant_links() -> None:
    seed_url = "https://nursing.example.edu/program"
    assert should_follow_discovered_url(
        seed_url=seed_url,
        candidate_url="https://nursing.example.edu/program/admissions",
        link_text="Admissions",
        depth=0,
        max_depth=10,
    )
    assert not should_follow_discovered_url(
        seed_url=seed_url,
        candidate_url="https://news.example.edu/latest-update",
        link_text="News",
        depth=0,
        max_depth=10,
    )
    assert not should_follow_discovered_url(
        seed_url=seed_url,
        candidate_url="https://external.example.com/apply",
        link_text="Apply",
        depth=0,
        max_depth=10,
    )


def test_parse_html_document_extracts_title_text_and_links() -> None:
    html = """
    <html>
      <head><title>Admissions | Nurse Anesthesia</title></head>
      <body>
        <h1>Admissions</h1>
        <p>Application deadline: May 1, 2027</p>
        <a href="/program/tuition">Tuition and Fees</a>
      </body>
    </html>
    """
    parsed = parse_html_document("https://example.edu/program", html)
    assert parsed.title == "Admissions | Nurse Anesthesia"
    assert "Application deadline: May 1, 2027" in parsed.normalized_text
    assert parsed.links[0].url == "https://example.edu/program/tuition"


def test_extract_site_data_candidates_capture_manual_review_candidates() -> None:
    text = "\n".join(
        [
            "Applications open December 1, 2026",
            "Application deadline: May 1, 2027",
            "Minimum of 1 year critical care experience required in adult ICU",
            "Three letters of recommendation are required",
            "Current ACLS and PALS certification required",
            "Statistics prerequisite required. Minimum grade B. 3 credit hours.",
            "Organic chemistry recommended.",
            "One research course is required with a grade of B or better.",
        ]
    )
    candidates, schema_gaps = extract_site_data_candidates(
        page_type="admissions",
        page_url="https://example.edu/program/admissions",
        title="Admissions",
        normalized_text=text,
    )
    keys = {(row["candidate_group"], row["candidate_key"]) for row in candidates}

    assert ("application", "application_open") in keys
    assert ("application", "final_deadline") in keys
    assert ("requirement", "icu_requirement") in keys
    assert ("requirement", "recommendation") in keys
    assert ("prerequisite", "statistics") in keys
    assert ("prerequisite", "chemistry_organic") in keys
    assert ("prerequisite", "research") in keys
    assert any(gap["proposed_key"] == "icu_scope_detail" for gap in schema_gaps)


def test_extract_site_data_candidates_capture_extended_prerequisite_taxonomy() -> None:
    text = "\n".join(
        [
            "One biology course is required besides anatomy and physiology.",
            "English composition is required before matriculation.",
            "Two social science courses are required.",
            "One additional upper-level science or math course is required.",
            "Chemistry or biochemistry course required.",
            "Chemistry and/or physics prerequisite block required.",
        ]
    )
    candidates, _schema_gaps = extract_site_data_candidates(
        page_type="admissions",
        page_url="https://example.edu/program/admissions",
        title="Admissions",
        normalized_text=text,
    )
    keys = {(row["candidate_group"], row["candidate_key"]) for row in candidates}

    assert ("prerequisite", "biology") in keys
    assert ("prerequisite", "writing") in keys
    assert ("prerequisite", "social_science") in keys
    assert ("prerequisite", "upper_level_science_math") in keys
    assert ("prerequisite", "chemistry_flexible") in keys
    assert ("prerequisite", "chemistry_physics") in keys


def test_extract_site_data_candidates_routes_english_multi_exam_to_dedicated_table() -> None:
    text = "\n".join(
        [
            "International applicants must submit TOEFL iBT 100 or IELTS 7.0.",
            "A Duolingo score may also be considered.",
        ]
    )
    _candidates, schema_gaps = extract_site_data_candidates(
        page_type="admissions",
        page_url="https://example.edu/program/admissions",
        title="Admissions",
        normalized_text=text,
    )
    assert any(
        gap["proposed_table"] == "public.site_detail_english_scores"
        and gap["proposed_key"] == "english_exam_multi_score"
        for gap in schema_gaps
    )


def test_extract_site_data_candidates_emits_program_level_english_requirement_candidate() -> None:
    text = "International applicants must submit TOEFL iBT 100 or IELTS 7.0."
    candidates, _schema_gaps = extract_site_data_candidates(
        page_type="admissions",
        page_url="https://example.edu/program/admissions",
        title="Admissions",
        normalized_text=text,
    )

    english_candidates = [
        row
        for row in candidates
        if row["candidate_group"] == "requirement" and row["candidate_key"] == "english_requirement"
    ]

    assert len(english_candidates) == 1
    assert english_candidates[0]["candidate_value_json"]["requirement_level"] == "conditional"
    assert english_candidates[0]["review_status"] == "unreviewed"


def test_extract_site_data_candidates_marks_gre_not_required_explicitly() -> None:
    text = "GRE is not required. Applicants must hold current CCRN certification."
    candidates, _schema_gaps = extract_site_data_candidates(
        page_type="faq",
        page_url="https://example.edu/program/faq",
        title="FAQ",
        normalized_text=text,
    )

    gre_candidates = [
        row
        for row in candidates
        if row["candidate_group"] == "requirement" and row["candidate_key"] == "gre"
    ]

    assert len(gre_candidates) == 1
    assert gre_candidates[0]["candidate_value_json"]["requirement_level"] == "not_required"


def test_fetch_page_handles_pdf_without_nul_storage(monkeypatch) -> None:
    body = b"%PDF-1.4\x00binary"

    class _Headers:
        def get_content_type(self) -> str:
            return "application/pdf"

    class _Response:
        headers = _Headers()
        status = 200

        def read(self) -> bytes:
            return body

        def geturl(self) -> str:
            return "https://example.edu/catalog.pdf"

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    class _Proc:
        returncode = 0
        stdout = b"Official PDF text"

    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout=30: _Response())
    monkeypatch.setattr("subprocess.run", lambda *args, **kwargs: _Proc())

    fetched = fetch_page("https://example.edu/catalog.pdf")

    assert fetched.content_type == "application/pdf"
    assert fetched.raw_html == base64.b64encode(body).decode("ascii")
    assert fetched.normalized_text == "Official PDF text"
