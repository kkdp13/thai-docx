"""TDD: set_thai_run splits Thai (cs) vs Latin (ascii/hAnsi) font + size in one run."""
from docx import Document
from docx.shared import Pt

from thai_docx import set_thai_run
from conftest import rfonts_attr, child_attr


def test_mixed_font_split(roundtrip):
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("Hello โลก")
    set_thai_run(
        r,
        thai_font="TH Sarabun New",
        latin_font="Calibri",
        thai_size=Pt(16),
        latin_size=Pt(11),
    )
    doc = roundtrip(doc)
    run = doc.paragraphs[0].runs[0]

    # Latin slots
    assert rfonts_attr(run, "ascii") == "Calibri"
    assert rfonts_attr(run, "hAnsi") == "Calibri"
    # Thai (complex script) slot
    assert rfonts_attr(run, "cs") == "TH Sarabun New"

    # Sizes differ between ascii and complex script
    sz = child_attr(run, "sz")
    szcs = child_attr(run, "szCs")
    assert sz == "22"   # 11pt -> 22 half-points
    assert szcs == "32"  # 16pt -> 32 half-points
    assert sz != szcs


def test_bold_sets_both_b_and_bcs(roundtrip):
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("ตัวหนา")
    set_thai_run(r, thai_font="TH Sarabun New", bold=True)
    doc = roundtrip(doc)
    run = doc.paragraphs[0].runs[0]
    from conftest import has_child
    assert has_child(run, "b")
    assert has_child(run, "bCs")
