"""TDD: enforce_thai must fill complex-script properties on every run."""
import io

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

from thai_docx import enforce_thai, set_thai_run
from conftest import rfonts_attr, child_attr, has_child


def test_run_gets_cs_szcs_bcs_ics_bidi(roundtrip):
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("สวัสดีครับ")
    r.font.size = Pt(16)
    r.bold = True
    r.italic = True

    enforce_thai(doc)
    doc = roundtrip(doc)

    run = doc.paragraphs[0].runs[0]
    # complex-script font slot must be set
    assert rfonts_attr(run, "cs") is not None
    # complex-script size mirrors the ascii size
    assert child_attr(run, "szCs") == child_attr(run, "sz")
    # complex-script bold/italic flags present (so bold actually applies to Thai)
    assert has_child(run, "bCs")
    assert has_child(run, "iCs")
    # bidi language = th-TH
    assert child_attr(run, "lang", "bidi") == "th-TH"


def test_docdefaults_and_style_get_cs(roundtrip):
    doc = Document()
    doc.add_paragraph("ทดสอบ")
    enforce_thai(doc)
    doc = roundtrip(doc)

    # docDefaults rPrDefault must carry a cs font + szCs so inherited runs don't shrink
    rprdef = doc.styles.element.find(qn("w:docDefaults") + "/" + qn("w:rPrDefault") + "/" + qn("w:rPr"))
    assert rprdef is not None
    rfonts = rprdef.find(qn("w:rFonts"))
    assert rfonts is not None
    assert rfonts.get(qn("w:cs")) is not None
    assert rprdef.find(qn("w:szCs")) is not None


def test_heading_size_not_forced(roundtrip):
    """A run that inherits its size from a style must NOT get a hard szCs that shrinks it."""
    doc = Document()
    h = doc.add_heading("หัวข้อใหญ่", level=1)
    # heading run has no explicit sz — size comes from the 'Heading 1' style
    run = h.runs[0]
    assert run._element.rPr is None or run._element.rPr.find(qn("w:sz")) is None

    enforce_thai(doc)
    doc = roundtrip(doc)

    run = doc.paragraphs[0].runs[0]
    rpr = run._element.rPr
    # cs font is fine, but no hard szCs should be injected onto this run
    sz = rpr.find(qn("w:sz")) if rpr is not None else None
    szcs = rpr.find(qn("w:szCs")) if rpr is not None else None
    assert sz is None, "must not invent an ascii size on an inheriting run"
    assert szcs is None, "must not force szCs onto a run that inherits its size (would shrink heading)"


def test_idempotent():
    doc = Document()
    doc.add_paragraph("ภาษาไทย").add_run(" more")
    enforce_thai(doc)

    buf1 = io.BytesIO(); doc.save(buf1)
    xml1 = buf1.getvalue()

    buf1.seek(0)
    doc2 = Document(buf1)
    enforce_thai(doc2)
    buf2 = io.BytesIO(); doc2.save(buf2)

    # Reopen both and compare document.xml bytes
    from docx import Document as D
    d1 = D(io.BytesIO(xml1))
    d2 = D(io.BytesIO(buf2.getvalue()))
    from lxml import etree
    s1 = etree.tostring(d1.element)
    s2 = etree.tostring(d2.element)
    assert s1 == s2, "enforce_thai must be idempotent on the document body"


def test_force_overwrites_cs(roundtrip):
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("คำ")
    # pre-set a deliberate cs font
    set_thai_run(r, thai_font="Angsana New")

    enforce_thai(doc, force=True, thai_font="TH Sarabun New")
    doc = roundtrip(doc)
    run = doc.paragraphs[0].runs[0]
    assert rfonts_attr(run, "cs") == "TH Sarabun New"


def test_force_false_keeps_existing_cs(roundtrip):
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("คำ")
    set_thai_run(r, thai_font="Angsana New")

    enforce_thai(doc, force=False, thai_font="TH Sarabun New")
    doc = roundtrip(doc)
    run = doc.paragraphs[0].runs[0]
    assert rfonts_attr(run, "cs") == "Angsana New", "force=False must not overwrite an intentional cs font"
