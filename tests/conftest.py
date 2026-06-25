"""Shared test helpers: build real .docx, save, reopen, and parse XML."""
import io

import pytest
from docx import Document
from docx.oxml.ns import qn


@pytest.fixture
def roundtrip():
    """Save a Document to bytes and reopen it — proves the XML really persists."""

    def _roundtrip(doc):
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return Document(buf)

    return _roundtrip


def run_rpr(run):
    """Return the <w:rPr> element of a run (or None)."""
    return run._element.rPr


def rfonts_attr(run, attr):
    """Return w:rFonts/@<attr> for a run, e.g. attr='cs' -> w:rFonts w:cs."""
    rpr = run._element.rPr
    if rpr is None:
        return None
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        return None
    return rfonts.get(qn("w:" + attr))


def child_attr(run, child, attr="val"):
    """Return <w:child w:attr> value from a run's rPr."""
    rpr = run._element.rPr
    if rpr is None:
        return None
    el = rpr.find(qn("w:" + child))
    if el is None:
        return None
    return el.get(qn("w:" + attr))


def has_child(run, child):
    rpr = run._element.rPr
    if rpr is None:
        return False
    return rpr.find(qn("w:" + child)) is not None
