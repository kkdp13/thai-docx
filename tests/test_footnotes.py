"""TDD: footnotes/endnotes live in blob-only parts — enforce_thai + the scanner
must still reach the Thai runs inside them.

python-docx maps footnotes.xml/endnotes.xml to a generic ``Part`` (``.blob``
only, no ``.element``). A naive iterator skips them, so a footnote citation in
Thai never gets its complex-script ``w:cs`` font and renders broken. These
tests inject a real footnotes (and endnotes) part via OOXML, round-trip through
``doc.save``, and assert the fix actually persisted into the saved package.
"""
import io
import zipfile

from docx import Document
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml.ns import qn

from thai_docx import enforce_thai
from thai_docx.verify_thai_docx import scan_docx

_NSW = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

_FOOTNOTES_CT = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"
)
_FOOTNOTES_RT = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes"
)
_ENDNOTES_CT = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.endnotes+xml"
)
_ENDNOTES_RT = (
    "http://schemas.openxmlformats.org/officeDocument/2006/relationships/endnotes"
)


def _notes_xml(root_tag, note_tag, thai_text):
    """Minimal valid footnotes/endnotes XML with one Thai-bearing note."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:{root} xmlns:w="{ns}">'
        '<w:{note} w:type="separator" w:id="-1">'
        "<w:p><w:r><w:separator/></w:r></w:p></w:{note}>"
        '<w:{note} w:type="continuationSeparator" w:id="0">'
        "<w:p><w:r><w:continuationSeparator/></w:r></w:p></w:{note}>"
        '<w:{note} w:id="1"><w:p><w:r><w:t>{thai}</w:t></w:r></w:p></w:{note}>'
        "</w:{root}>"
    ).format(root=root_tag, note=note_tag, ns=_NSW, thai=thai_text).encode("utf-8")


def _attach_part(doc, partname, content_type, reltype, blob):
    main = doc.part
    part = Part(PackURI(partname), content_type, blob, main.package)
    main.relate_to(part, reltype)
    return part


def _doc_with_footnote(thai="เชิงอรรถภาษาไทย"):
    doc = Document()
    doc.add_paragraph("เนื้อความหลัก")
    _attach_part(
        doc,
        "/word/footnotes.xml",
        _FOOTNOTES_CT,
        _FOOTNOTES_RT,
        _notes_xml("footnotes", "footnote", thai),
    )
    return doc


def _doc_with_endnote(thai="อ้างอิงท้ายเรื่อง"):
    doc = Document()
    doc.add_paragraph("เนื้อความหลัก")
    _attach_part(
        doc,
        "/word/endnotes.xml",
        _ENDNOTES_CT,
        _ENDNOTES_RT,
        _notes_xml("endnotes", "endnote", thai),
    )
    return doc


def _save_reopen(doc):
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return Document(buf), buf


def _footnotes_blob(buf, name):
    buf.seek(0)
    z = zipfile.ZipFile(buf)
    return z.read(name)


def test_enforce_sets_cs_in_footnote(tmp_path):
    """After enforce_thai, the Thai footnote run carries w:cs in the SAVED file."""
    doc = _doc_with_footnote()
    enforce_thai(doc)
    _doc2, buf = _save_reopen(doc)

    xml = _footnotes_blob(buf, "word/footnotes.xml").decode("utf-8")
    # the complex-script font slot must now be present on the footnote run
    assert "w:cs=" in xml, "footnote run did not receive a w:cs font slot"
    assert "TH Sarabun New" in xml
    # bidi language too, mirroring the body-run treatment
    assert 'w:bidi="th-TH"' in xml


def test_enforce_sets_cs_in_endnote(tmp_path):
    doc = _doc_with_endnote()
    enforce_thai(doc)
    _doc2, buf = _save_reopen(doc)

    xml = _footnotes_blob(buf, "word/endnotes.xml").decode("utf-8")
    assert "w:cs=" in xml, "endnote run did not receive a w:cs font slot"
    assert "TH Sarabun New" in xml


def test_thai_digits_convert_inside_footnote(tmp_path):
    """thai_digits=True must reach footnote text through the blob write-back."""
    doc = _doc_with_footnote(thai="หน้า 123")
    enforce_thai(doc, thai_digits=True)
    _doc2, buf = _save_reopen(doc)

    xml = _footnotes_blob(buf, "word/footnotes.xml").decode("utf-8")
    assert "๑๒๓" in xml, "ASCII digits in footnote were not converted to Thai"
    assert "123" not in xml


def test_scanner_flags_dirty_footnote(tmp_path):
    """A footnote whose Thai run lacks w:cs must be reported by the scanner."""
    doc = _doc_with_footnote()  # NOT enforced — footnote run is bare
    p = tmp_path / "dirty_fn.docx"
    doc.save(str(p))

    problems = scan_docx(str(p))
    assert any("cs" in pr.reason for pr in problems), (
        "scanner missed a dirty footnote run"
    )
    assert any("เชิงอรรถ" in pr.text for pr in problems)


def test_scanner_clean_after_enforce_footnote(tmp_path):
    """After enforce_thai the footnote run must no longer be flagged."""
    doc = _doc_with_footnote()
    enforce_thai(doc)
    p = tmp_path / "clean_fn.docx"
    doc.save(str(p))

    problems = scan_docx(str(p))
    # no problem should mention the footnote text anymore
    assert not any("เชิงอรรถ" in pr.text for pr in problems), (
        f"footnote still flagged after enforce: {problems}"
    )
