"""TDD: embed_fonts — obfuscation + valid package with font parts."""
import glob
import io
import warnings
import zipfile

import pytest
from docx import Document

from thai_docx import enforce_thai, embed_fonts
from thai_docx.fonts import _obfuscate


def _a_ttf():
    for pat in (
        "/System/Library/Fonts/Supplemental/*.ttf",
        "/usr/share/fonts/**/*.ttf",
        "/Library/Fonts/*.ttf",
    ):
        hits = glob.glob(pat, recursive=True)
        if hits:
            return hits[0]
    return None


def test_obfuscation_is_reversible():
    data = bytes(range(64))
    guid = "{00112233-4455-6677-8899-AABBCCDDEEFF}"
    assert _obfuscate(_obfuscate(data, guid), guid) == data
    # only first 32 bytes change
    out = _obfuscate(data, guid)
    assert out[32:] == data[32:]
    assert out[:32] != data[:32]


def test_no_font_paths_warns_and_skips():
    doc = Document()
    doc.add_paragraph("ทดสอบ")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        n = embed_fonts(doc, {})
    assert n == 0
    assert any("no font" in str(x.message).lower() for x in w)


def test_embed_produces_valid_package():
    ttf = _a_ttf()
    if not ttf:
        pytest.skip("no .ttf available on this machine")
    doc = Document()
    doc.add_paragraph("ฝังฟอนต์")
    enforce_thai(doc)
    n = embed_fonts(doc, {"TH Sarabun New": {"regular": ttf, "bold": ttf}})
    assert n == 1

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    # reopens without error
    Document(buf)
    buf.seek(0)
    z = zipfile.ZipFile(buf)
    assert any("word/fonts/font" in x for x in z.namelist())
    assert b"obfuscatedFont" in z.read("[Content_Types].xml")
    assert b"embedTrueTypeFonts" in z.read("word/settings.xml")
    ft = z.read("word/fontTable.xml")
    assert b"embedRegular" in ft and b"embedBold" in ft
