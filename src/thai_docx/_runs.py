"""Iterate over *every* run element in a document, across all parts.

Word stores runs (``w:r``) not only in ``document.xml`` body but also inside
tables, headers/footers, footnotes/endnotes, text boxes (``w:txbxContent``)
and even numbering definitions. A Thai fix that only walks ``doc.paragraphs``
silently misses half of them — so we walk the raw XML of every relevant part.
"""
from docx.oxml.ns import qn

_R = qn("w:r")


def _iter_part_elements(doc):
    """Yield the root XML element of every part whose runs we must fix."""
    main = doc.part
    yield main.element  # document.xml

    seen = set()

    def add(part):
        if part is None:
            return
        pid = id(part)
        if pid in seen:
            return
        seen.add(pid)
        el = getattr(part, "element", None)
        if el is not None:
            yield_parts.append(el)

    yield_parts = []
    # headers / footers
    for section in doc.sections:
        for hf in (
            section.header, section.first_page_header, section.even_page_header,
            section.footer, section.first_page_footer, section.even_page_footer,
        ):
            try:
                add(hf.part)
            except Exception:
                pass

    # related parts: footnotes, endnotes, numbering, comments
    try:
        rels = main.rels
    except Exception:
        rels = {}
    for rel in list(rels.values()):
        if rel.is_external:
            continue
        target = rel.target_part
        partname = str(getattr(target, "partname", ""))
        if any(k in partname for k in (
            "footnotes", "endnotes", "numbering", "comments",
        )):
            el = getattr(target, "element", None)
            if el is not None and id(el) not in {id(e) for e in yield_parts}:
                yield_parts.append(el)

    for el in yield_parts:
        yield el


def iter_runs(doc):
    """Yield every ``w:r`` element in the document, across all parts.

    Text-box runs live inside ``w:txbxContent`` within the body/header XML, so
    a recursive ``iter`` over each part's root naturally includes them.
    """
    seen_roots = []
    for root in _iter_part_elements(doc):
        if any(root is r for r in seen_roots):
            continue
        seen_roots.append(root)
        for r in root.iter(_R):
            yield r
