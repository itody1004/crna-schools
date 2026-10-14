from datetime import date

from backend.ingest.school_search.client import parse_detail_record, parse_result_cards


def test_parse_result_cards() -> None:
    html = """
    <html><body>
      <div class="result">
        <form action='/(S(test))/SchoolSearch/SchoolSearchDetails' method="post">
          <input type="hidden" name="schoolID" value="0012H00001dj7qmQAA" />
          <h5><a href="#" onclick="submitDetailsForm(this)">AdventHealth University Nurse Anesthesia Program</a></h5>
        </form>
        <p>671 Winyah Drive<br>Orlando, FL 32803-1226</p>
        <p>
          Accreditation Status: Continued Accreditation<br />
          Date Of Last Review: May 2020<br />
          Date Of Next Review: May 2030
        </p>
      </div>
      <div class="button-group last"></div>
    </body></html>
    """
    cards = parse_result_cards(html)
    assert len(cards) == 1
    card = cards[0]
    assert card.school_search_id == "0012H00001dj7qmQAA"
    assert card.program_name == "AdventHealth University Nurse Anesthesia Program"
    assert card.state == "FL"
    assert card.city == "Orlando"
    assert card.accreditation_status == "Continued Accreditation"
    assert card.dlr_date == date(2020, 5, 1)
    assert card.nrd_date == date(2030, 5, 1)


def test_parse_detail_record() -> None:
    html = """
    <html><body>
      <div class="crna-search-title"><h5>AdventHealth University Nurse Anesthesia Program</h5></div>
      <div class="info-block">
        <h5>Details</h5>
        <p>671 Winyah Drive<br>Orlando, FL 32803-1226</p>
        <p>
          <b>Date of Last Review:</b> May 2020<br>
          <b>Date of Next Review:</b> May 2030<br>
          <b>Accreditation Status:</b> Continued Accreditation
        </p>
        <p>
          <b>Phone:</b> (407) 303-9331<br>
          <b>Website:</b> <a href="https://www.ahu.edu/"> https://www.ahu.edu/</a><br>
          <b>Email:</b> <a href="mailto:info.dnap@ahu.edu">info.dnap@ahu.edu</a>
        </p>
      </div>
      <div class="info-block">
        <h5>Contacts</h5>
        <p><b>Program Administrator:</b> Dr. Jill Mason</p>
      </div>
      <div class="info-block">
        <h5>Program Highlights</h5>
        <p>Great program.</p>
      </div>
      <div class="info-block">
        <h5>Degrees</h5>
        <h4>Doctor of Nurse Anesthesia Practice (Entry Level)</h4>
        <ul class="list-group list-group-flush">
          <li class="list-group-item active">Degree Information</li>
          <li class="list-group-item"><b>Degree Type:</b> Doctoral</li>
          <li class="list-group-item"><b>Degree Structure:</b> Entry Level</li>
          <li class="list-group-item"><b>Duration (in months):</b> 36</li>
          <li class="list-group-item"><b>Start Month</b> May</li>
          <li class="list-group-item"><b>Credit Hours for Degree:</b> 127</li>
        </ul>
        <ul class="list-group list-group-flush">
          <li class="list-group-item active">Admission Requirements</li>
          <li class="list-group-item"><b>Suggested GPA:</b> 3.50</li>
          <li class="list-group-item"><b>Years of Critical Care Experience Required:</b> 2</li>
        </ul>
      </div>
    </body></html>
    """
    detail = parse_detail_record(html, school_search_id="0012H00001dj7qmQAA")
    assert detail.school_search_id == "0012H00001dj7qmQAA"
    assert detail.program_name == "AdventHealth University Nurse Anesthesia Program"
    assert detail.dlr_date == date(2020, 5, 1)
    assert detail.nrd_date == date(2030, 5, 1)
    assert detail.contacts["Program Administrator"] == "Dr. Jill Mason"
    assert len(detail.degree_options) == 1
    assert detail.degree_options[0].sections["Degree Information"]["Degree Type"] == "Doctoral"
