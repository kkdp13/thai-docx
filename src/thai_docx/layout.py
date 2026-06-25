"""Paragraph/page layout fixes for Thai documents.

* ``fix_line_spacing`` — switch line spacing to **At least** instead of
  **Exactly**, so tall Thai stacks (upper vowel + tone mark) are never clipped.
* ``apply_thai_gov_layout`` — A4 page, standard Thai-government margins, and
  TH Sarabun New at 16pt on the Normal style. (Crest/letterhead is left as a
  TODO — see SKILL.md — because it needs an image asset.)
"""
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, Length

from ._xml import get_or_add, set_attr, rfonts
from .enforce import DEFAULT_THAI_FONT


def _half_points(size):
    if isinstance(size, Length):
        return int(round(size.pt * 2))
    return int(size)


def fix_line_spacing(doc, min_pt=Pt(0)):
    """Set every paragraph's spacing to lineRule='atLeast'.

    With 'exact' line rules, Word crops the top of Thai tone marks. 'atLeast'
    keeps the requested rhythm but lets a tall line grow when it must.

    ``min_pt`` is the floor height (in Pt) — if a paragraph already requests a
    larger line, that larger value is kept.
    """
    # 'w:line' is measured in twentieths of a point.
    floor = int(round(min_pt.pt * 20)) if isinstance(min_pt, Length) else int(min_pt) * 20
    for para in doc.paragraphs:
        _set_at_least(para._p, floor)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    _set_at_least(para._p, floor)
    return doc


def _set_at_least(p_el, floor_twentieths):
    pPr = p_el.get_or_add_pPr()
    spacing = get_or_add(pPr, "w:spacing")
    current = spacing.get(qn("w:line"))
    rule = spacing.get(qn("w:lineRule"))
    # Only override 'exact'/'auto'; compute a sensible line height.
    line_val = None
    if current and rule in ("exact", "atLeast"):
        line_val = max(int(current), floor_twentieths) if floor_twentieths else int(current)
    elif floor_twentieths:
        line_val = floor_twentieths
    if line_val:
        set_attr(spacing, "w:line", str(line_val))
    set_attr(spacing, "w:lineRule", "atLeast")


# pPr child order (subset) — w:spacing must precede w:ind etc.; get_or_add in
# _xml only orders rPr children, so we rely on python-docx's get_or_add_pPr +
# spacing already being early. spacing is created fresh and appended which is
# acceptable here because a bare pPr typically has nothing after it.


def apply_thai_gov_layout(
    doc,
    *,
    thai_font=DEFAULT_THAI_FONT,
    size_pt=16,
    top_mm=25,
    bottom_mm=20,
    left_mm=30,
    right_mm=20,
):
    """Apply A4 page + standard Thai-government margins + TH Sarabun 16pt.

    Margins follow the common ระเบียบสารบรรณ convention (ขอบบน 2.5 ซม.,
    ขอบล่าง 2 ซม., ขอบซ้าย 3 ซม., ขอบขวา 2 ซม.). Adjust per your office.

    TODO (scaffold): national crest (ครุฑ) / letterhead image and the precise
    block layout of หนังสือราชการ are NOT applied — they require an image asset
    and a chosen document class (บันทึกข้อความ vs หนังสือภายนอก).
    """
    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(top_mm)
        section.bottom_margin = Mm(bottom_mm)
        section.left_margin = Mm(left_mm)
        section.right_margin = Mm(right_mm)

    # Normal style -> TH Sarabun New at the requested size (both slots)
    normal = doc.styles["Normal"]
    rpr = normal.element.get_or_add_rPr()
    rf = rfonts(rpr)
    set_attr(rf, "w:ascii", thai_font)
    set_attr(rf, "w:hAnsi", thai_font)
    set_attr(rf, "w:cs", thai_font)
    hp = str(_half_points(Pt(size_pt)))
    set_attr(get_or_add(rpr, "w:sz"), "w:val", hp)
    set_attr(get_or_add(rpr, "w:szCs"), "w:val", hp)
    return doc
