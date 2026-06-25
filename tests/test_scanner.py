"""TDD: verify_thai_docx scanner — exit 0 when clean, non-zero when a run lacks cs."""
import io
import subprocess
import sys
from pathlib import Path

from docx import Document

from thai_docx import enforce_thai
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


def test_cli_scans_folder(tmp_path):
    _make(tmp_path, "a.docx", enforce=True)
    _make(tmp_path, "b.docx", enforce=False)  # one bad file in the folder
    r = subprocess.run(
        [sys.executable, "-m", "thai_docx.verify_thai_docx", str(tmp_path)],
        capture_output=True, text=True,
    )
    assert r.returncode != 0, "folder scan must fail if any file is bad"
