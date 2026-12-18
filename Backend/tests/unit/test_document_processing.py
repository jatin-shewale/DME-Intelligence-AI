from app.document_processing.service import parse_document


def test_text_document_parser_preserves_page_source():
    result = parse_document("clinical-note.txt", b"Encounter note\nPatient reports limited mobility.")

    assert result["provider"] == "utf-8-text"
    assert result["pages"][0]["page"] == 1
    assert "limited mobility" in result["pages"][0]["text"]


def test_unsupported_document_format_fails_explicitly():
    try:
        parse_document("records.csv", b"a,b")
    except ValueError as exc:
        assert "Unsupported document format" in str(exc)
    else:
        raise AssertionError("Unsupported file types must not be interpreted as text")
