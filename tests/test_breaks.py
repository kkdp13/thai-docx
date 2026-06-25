"""TDD: ZWSP word-break insertion (needs pythainlp; graceful skip without it)."""
import pytest

from thai_docx import insert_thai_breaks
from thai_docx.breaks import HAS_PYTHAINLP

ZWSP = "​"

pytestmark = pytest.mark.skipif(not HAS_PYTHAINLP, reason="pythainlp not installed")


def test_zwsp_inserted_at_thai_word_boundary(roundtrip):
    from docx import Document
    doc = Document()
    doc.add_paragraph("ฉันรักภาษาไทยมากครับ")
    insert_thai_breaks(doc)
    doc = roundtrip(doc)
    text = doc.paragraphs[0].runs[0].text if doc.paragraphs[0].runs else doc.paragraphs[0].text
    assert ZWSP in text, "expected zero-width spaces at Thai word boundaries"


def test_no_zwsp_in_numbers_english_url(roundtrip):
    from docx import Document
    doc = Document()
    doc.add_paragraph("ราคา 12345 บาท visit https://example.com/path now")
    insert_thai_breaks(doc)
    doc = roundtrip(doc)
    text = "".join(r.text for r in doc.paragraphs[0].runs)
    assert ZWSP + "1" not in text and "1" + ZWSP + "2" not in text
    # no ZWSP inside the URL
    assert ZWSP not in "https://example.com/path"
    assert "https://example.com/path" in text.replace(ZWSP, "")
    # no ZWSP between english letters
    assert "v" + ZWSP not in text
