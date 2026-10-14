from datetime import date

from backend.ingest.coa.table import (
    dedupe_coa_rows,
    extract_city_state,
    parse_coa_date,
    parse_coa_rows_from_html,
)


def test_parse_coa_date() -> None:
    assert parse_coa_date("8/18/2024") == date(2024, 8, 18)
    assert parse_coa_date("4/2026") == date(2026, 4, 1)
    assert parse_coa_date("August 2026") == date(2026, 8, 1)
    assert parse_coa_date("October 2029") == date(2029, 10, 1)
    assert parse_coa_date("10/1//2031") == date(2031, 10, 1)
    assert parse_coa_date("\u200b5/31/2033") == date(2033, 5, 31)
    assert parse_coa_date("Dep 31") is None


def test_parse_and_dedupe_rows() -> None:
    html = """
    <html><body>
      <table>
        <tbody>
          <tr>
            <td>Alpha University Nurse Anesthesia Program</td>
            <td>8/18/2024</td>
            <td>10/13/2014</td>
            <td><a href="/decision-1">Continued Accreditation</a></td>
          </tr>
          <tr>
            <td>Alpha University Nurse Anesthesia Program</td>
            <td>8/2025</td>
            <td>10/13/2018</td>
            <td><a href="/decision-2">Continued Accreditation</a></td>
          </tr>
          <tr>
            <td>Beta Medical Center Program</td>
            <td>1/2027</td>
            <td>1/2020</td>
            <td><a href="/decision-3">Accredited</a></td>
          </tr>
          <tr>
            <td>Gamma Nurse Anesthesia Program (Voluntary Program Closure 8/31/2026)</td>
            <td>8/2036</td>
            <td>8/2026</td>
            <td><a href="/decision-4">Continued Accreditation</a></td>
          </tr>
        </tbody>
      </table>
    </body></html>
    """
    rows = parse_coa_rows_from_html(html, source_url="https://www.coacrna.org/path/")
    assert len(rows) == 4

    deduped, duplicates = dedupe_coa_rows(rows)
    assert len(deduped) == 3
    assert duplicates
    assert duplicates["alphauniversitynurseanesthesiaprogram"] == 2

    alpha = next(x for x in deduped if "alphauniversity" in x.coa_program_name_norm)
    assert alpha.dlr_date == date(2018, 10, 13)
    assert alpha.decision_pdf_url == "https://www.coacrna.org/decision-2"

    gamma = next(x for x in deduped if "gammanurseanesthesiaprogram" in x.coa_program_name_norm)
    assert gamma.coa_program_name == "Gamma Nurse Anesthesia Program"
    assert gamma.closure_effective_raw == "Voluntary Program Closure 8/31/2026"
    assert gamma.closure_effective_date == date(2026, 8, 31)


def test_extract_city_state() -> None:
    city, state = extract_city_state(
        "Carson Newman University Nurse Anesthesiology Program, Jefferson City, TN"
    )
    assert city == "Jefferson City"
    assert state == "TN"

    city2, state2 = extract_city_state("AdventHealth University Nurse Anesthesia Program")
    assert city2 == "Unknown"
    assert state2 == "NA"
