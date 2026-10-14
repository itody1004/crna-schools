from backend.normalization import clean_text, normalize_gre, normalize_requirement_flag, parse_float, parse_int


def test_normalize_gre() -> None:
    assert normalize_gre("Required") == "required"
    assert normalize_gre("Not required") == "not_required"
    assert normalize_gre("Conditionally required(Y)") == "conditional"
    assert normalize_gre("Preferred") == "preferred"
    assert normalize_gre("-") == "unknown"


def test_clean_text_strips_hidden_spacing_characters() -> None:
    assert clean_text("Continued Accreditation\u200b\ufeff") == "Continued Accreditation"


def test_normalize_requirement_flag() -> None:
    required = normalize_requirement_flag("O-1")
    recommended = normalize_requirement_flag("R")
    not_required = normalize_requirement_flag("X")
    unknown = normalize_requirement_flag("16")

    assert required.level == "required"
    assert required.variant_note == "1"
    assert recommended.level == "recommended"
    assert not_required.level == "not_required"
    assert unknown.level == "unknown"


def test_parse_number_helpers() -> None:
    assert parse_int("$12,345") == 12345
    assert parse_int("abc") is None
    assert parse_float("3.50") == 3.5
    assert parse_float("about 1045 cases") == 1045.0
    assert parse_float("") is None
