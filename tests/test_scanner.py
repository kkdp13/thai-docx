"""TDD: verify_thai_docx scanner — exit 0 when clean, non-zero when a run lacks cs."""
import io
import subprocess
import sys
from pathlib import Path

from docx import Document

from docx.shared import Pt

from thai_docx import enforce_thai, set_thai_run
from thai_docx.verify_thai_docx import scan_docx


def _make(tmp_path, name, enforce=False):
    doc = Document()
    doc.add_paragraph("ทดสอบภาษาไทย")
    if enforce:
        enforce_thai(doc)
    p = tmp_path / name
    doc.save(str(p))
    return p


def test_scan_clean_returns_no_problems(tmp_path):
    p = _make(tmp_path, "clean.docx", enforce=True)
    problems = scan_docx(str(p))
    assert problems == []


def test_scan_dirty_finds_missing_cs(tmp_path):
    p = _make(tmp_path, "dirty.docx", enforce=False)
    problems = scan_docx(str(p))
    assert len(problems) >= 1
    assert any("cs" in pr.reason for pr in problems)


def test_cli_exit_codes(tmp_path):
    clean = _make(tmp_path, "clean2.docx", enforce=True)
    dirty = _make(tmp_path, "dirty2.docx", enforce=False)

    r_ok = subprocess.run(
        [sys.executable, "-m", "thai_docx.verify_thai_docx", str(clean)],
        capture_output=True, text=True,
    )
    assert r_ok.returncode == 0, r_ok.stdout + r_ok.stderr

    r_bad = subprocess.run(
        [sys.executable, "-m", "thai_docx.verify_thai_docx", str(dirty)],
        capture_output=True, text=True,
    )
    assert r_bad.returncode != 0


def test_scanner_allows_distinct_thai_size(tmp_path):
    """A deliberate szCs != sz (Thai bigger than Latin) must NOT be flagged.

    set_thai_run lets a document pin a different Thai size; the old scanner
    treated 'szCs != sz' as broken and false-positived on this valid pattern.
    """
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("ไทย ABC")
    set_thai_run(
        r,
        thai_font="TH Sarabun New",
        latin_font="Calibri",
        thai_size=Pt(16),   # szCs = 32
        latin_size=Pt(11),  # sz   = 22  (deliberately different)
    )
    # also needs bidi to be fully clean
    enforce_thai(doc)  # idempotent; fills lang/bidi, keeps the distinct sizes
    out = tmp_path / "distinct.docx"
    doc.save(str(out))

    problems = scan_docx(str(out))
    assert problems == [], f"distinct Thai size must be valid, got {problems}"


def test_scanner_flags_missing_szcs(tmp_path):
    """A run with w:sz but NO w:szCs at all is still flagged (Thai size unset)."""
    doc = Document()
    p = doc.add_paragraph()
    r = p.add_run("ขนาดไม่ครบ")
    r.font.size = Pt(14)  # python-docx writes w:sz only, no szCs
    out = tmp_path / "no_szcs.docx"
    doc.save(str(out))

    problems = scan_docx(str(out))
    assert any("szCs" in pr.reason for pr in problems)


def test_cli_scans_folder(tmp_path):
    _make(tmp_path, "a.docx", enforce=True)
    _make(tmp_path, "b.docx", enforce=False)  # one bad file in the folder
    r = subprocess.run(
        [sys.executable, "-m", "thai_docx.verify_thai_docx", str(tmp_path)],
        capture_output=True, text=True,
    )
    assert r.returncode != 0, "folder scan must fail if any file is bad"
