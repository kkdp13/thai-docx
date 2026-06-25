"""TDD: Tier-1 features — file ingest, line spacing, full run coverage, layout, fill."""
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

from thai_docx import (
    enforce_thai,
    enforce_thai_file,
    fix_line_spacing,
    apply_thai_gov_layout,
    fill_template,
)
from conftest import rfonts_attr


def test_enforce_thai_file_roundtrip(tmp_path):
    src = tmp_path / "in.docx"
    out = tmp_path / "out.docx"
    d = Document()
    d.add_paragraph("เอกสารเดิม")
    d.save(str(src))

    enforce_thai_file(str(src), str(out))
    d2 = Document(str(out))
    run = d2.paragraphs[0].runs[0]
    assert rfonts_attr(run, "cs") is not None


def test_fix_line_spacing_at_least(roundtrip):
    doc = Document()
    p = doc.add_paragraph("บรรทัดที่มีวรรณยุกต์ ป้ำ ฟิ่ง")
    fix_line_spacing(doc, min_pt=Pt(20))
    doc = roundtrip(doc)
    pPr = doc.paragraphs[0]._p.pPr
    spacing = pPr.find(qn("w:spacing"))
    assert spacing is not None
    assert spacing.get(qn("w:lineRule")) == "atLeast"


def test_fix_line_spacing_preserves_proportional(roundtrip):
    """Proportional (lineRule='auto', e.g. 1.5x) spacing must be left untouched."""
    doc = Document()
    p = doc.add_paragraph("บรรทัด 1.5 เท่า")
    # set 1.5x proportional spacing the way Word does (line=360 = 1.5*240, auto)
    pPr = p._p.get_or_add_pPr()
    spacing = pPr.makeelement(qn("w:spacing"), {})
    spacing.set(qn("w:line"), "360")
    spacing.set(qn("w:lineRule"), "auto")
    pPr.append(spacing)

    fix_line_spacing(doc)  # no floor
    doc = roundtrip(doc)

    sp = doc.paragraphs[0]._p.pPr.find(qn("w:spacing"))
    assert sp.get(qn("w:lineRule")) == "auto", "proportional spacing was clobbered"
    assert sp.get(qn("w:line")) == "360"


def test_fix_line_spacing_rewrites_exact(roundtrip):
    """'exact' (the clipping rule) is rewritten to 'atLeast'."""
    doc = Document()
    p = doc.add_paragraph("บรรทัดความสูงคงที่")
    pPr = p._p.get_or_add_pPr()
    spacing = pPr.makeelement(qn("w:spacing"), {})
    spacing.set(qn("w:line"), "240")
    spacing.set(qn("w:lineRule"), "exact")
    pPr.append(spacing)

    fix_line_spacing(doc)
    doc = roundtrip(doc)

    sp = doc.paragraphs[0]._p.pPr.find(qn("w:spacing"))
    assert sp.get(qn("w:lineRule")) == "atLeast", "exact must become atLeast"


def test_fix_line_spacing_pPr_child_order(roundtrip):
    """Regression: fix_line_spacing must insert <w:spacing> at the schema-correct
    position inside CT_PPr (pStyle … numPr … spacing … ind).

    Previously <w:spacing> was created via the CT_RPr-only get_or_add helper,
    which placed it *before* pStyle on a styled/numbered/indented paragraph —
    invalid CT_PPr order, so Word flags the file unreadable/recoverable.
    """
    doc = Document()
    p = doc.add_paragraph("ย่อหน้ามีสไตล์ เลขข้อ และย่อหน้า")
    pPr = p._p.get_or_add_pPr()
    # Build pPr with pStyle + numPr + ind but deliberately NO spacing.
    pStyle = pPr.makeelement(qn("w:pStyle"), {qn("w:val"): "ListParagraph"})
    pPr.append(pStyle)
    numPr = pPr.makeelement(qn("w:numPr"), {})
    numPr.append(numPr.makeelement(qn("w:ilvl"), {qn("w:val"): "0"}))
    numPr.append(numPr.makeelement(qn("w:numId"), {qn("w:val"): "1"}))
    pPr.append(numPr)
    ind = pPr.makeelement(qn("w:ind"), {qn("w:left"): "720"})
    pPr.append(ind)
    assert pPr.find(qn("w:spacing")) is None  # precondition

    # min_pt > 0 so a paragraph with no spacing gets one created.
    fix_line_spacing(doc, min_pt=Pt(20))
    doc = roundtrip(doc)

    pPr = doc.paragraphs[0]._p.pPr
    order = [child.tag for child in pPr]
    i_pstyle = order.index(qn("w:pStyle"))
    i_numpr = order.index(qn("w:numPr"))
    i_spacing = order.index(qn("w:spacing"))
    i_ind = order.index(qn("w:ind"))
    # CT_PPr schema order: pStyle < numPr < spacing < ind
    assert i_pstyle < i_spacing, "pStyle must come before spacing"
    assert i_numpr < i_spacing, "numPr must come before spacing"
    assert i_spacing < i_ind, "spacing must come before ind"
    # and it really is an atLeast floor
    sp = pPr.find(qn("w:spacing"))
    assert sp.get(qn("w:lineRule")) == "atLeast"


def test_enforce_thai_file_overwrite_guard(tmp_path):
    """enforce_thai_file refuses to clobber an existing out_path unless asked."""
    src = tmp_path / "in.docx"
    out = tmp_path / "out.docx"
    d = Document()
    d.add_paragraph("ต้นฉบับ")
    d.save(str(src))
    # pre-existing destination with sentinel content
    existing = Document()
    existing.add_paragraph("ห้ามทับ")
    existing.save(str(out))

    import pytest
    with pytest.raises(FileExistsError):
        enforce_thai_file(str(src), str(out))
    # untouched
    assert Document(str(out)).paragraphs[0].text == "ห้ามทับ"

    # overwrite=True proceeds
    enforce_thai_file(str(src), str(out), overwrite=True)
    assert Document(str(out)).paragraphs[0].text == "ต้นฉบับ"


def test_enforce_thai_file_in_place_atomic(tmp_path):
    """In-place enforce (in_path == out_path) is allowed and applies Thai props."""
    path = tmp_path / "doc.docx"
    d = Document()
    d.add_paragraph("เอกสารแก้ในที่")
    d.save(str(path))

    enforce_thai_file(str(path), str(path))  # in-place, no overwrite flag needed
    run = Document(str(path)).paragraphs[0].runs[0]
    assert rfonts_attr(run, "cs") is not None
    # no leftover temp file in the dir
    leftovers = [p.name for p in tmp_path.iterdir() if p.name != "doc.docx"]
    assert leftovers == [], f"temp files leaked: {leftovers}"


def test_enforce_covers_tables_header_footer(roundtrip):
    doc = Document()
    # table
    t = doc.add_table(rows=1, cols=1)
    t.cell(0, 0).paragraphs[0].add_run("ตารางไทย")
    # header / footer
    sec = doc.sections[0]
    sec.header.paragraphs[0].add_run("หัวกระดาษ")
    sec.footer.paragraphs[0].add_run("ท้ายกระดาษ")

    enforce_thai(doc)
    doc = roundtrip(doc)

    cell_run = doc.tables[0].cell(0, 0).paragraphs[0].runs[0]
    assert rfonts_attr(cell_run, "cs") is not None
    hrun = doc.sections[0].header.paragraphs[0].runs[0]
    frun = doc.sections[0].footer.paragraphs[0].runs[0]
    assert rfonts_attr(hrun, "cs") is not None
    assert rfonts_attr(frun, "cs") is not None


def test_apply_gov_layout(roundtrip):
    doc = Document()
    doc.add_paragraph("ระเบียบสารบรรณ")
    apply_thai_gov_layout(doc)
    doc = roundtrip(doc)
    sec = doc.sections[0]
    # A4 width ~ 11906 twips; just assert it changed to A4-ish and margins set
    from docx.shared import Mm
    assert abs(sec.page_width - Mm(210)) < Mm(2)
    assert sec.left_margin > 0


def test_fill_template_keeps_thai_font(roundtrip):
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("เรียน {{name}} เรื่อง {{subject}}")
    from thai_docx import set_thai_run
    set_thai_run(r, thai_font="TH Sarabun New")

    fill_template(doc, {"name": "คุณสมชาย", "subject": "การประชุม"})
    doc = roundtrip(doc)
    text = "".join(rn.text for rn in doc.paragraphs[0].runs)
    assert "คุณสมชาย" in text
    assert "การประชุม" in text
    assert "{{" not in text
    # font preserved on the filled run(s)
    for rn in doc.paragraphs[0].runs:
        if rn.text.strip():
            assert rfonts_attr(rn, "cs") == "TH Sarabun New"
