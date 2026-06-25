#!/usr/bin/env python3
"""thai-docx quick start — build a Thai .docx, enforce complex-script, verify.

Run it:

    pip install -e ".[dev]"      # or: pip install thai-docx
    python examples/quickstart.py

It writes ``quickstart_out.docx`` next to this file and then runs the
``verify-thai-docx`` scanner on it. A clean file exits 0.
"""
from pathlib import Path

from docx import Document
from docx.shared import Pt

from thai_docx import enforce_thai, set_thai_run, clean_pdf_thai
from thai_docx.verify_thai_docx import scan_docx

OUT = Path(__file__).with_name("quickstart_out.docx")


def build_document() -> Document:
    doc = Document()

    # 1. Plain Thai paragraph.
    doc.add_paragraph("สวัสดีครับ ราคา 500 บาท")

    # 2. Clean Thai pasted from a PDF (fake spaces + zero-width junk) before use.
    messy = "ส วั ส ดี​ครับ"
    doc.add_paragraph(clean_pdf_thai(messy))      # -> "สวัสดีครับ"

    # 3. Mixed Thai + Latin in one run, different fonts/sizes, bold.
    p = doc.add_paragraph()
    run = p.add_run("Invoice ใบแจ้งหนี้")
    set_thai_run(run, thai_font="TH Sarabun New", latin_font="Calibri",
                 thai_size=Pt(16), latin_size=Pt(11), bold=True)

    # 4. The one line that fixes the complex-script slot for every run.
    enforce_thai(doc)
    return doc


def main() -> int:
    doc = build_document()
    doc.save(OUT)
    print(f"wrote {OUT}")

    problems = scan_docx(str(OUT))
    if problems:
        print(f"FAIL: {len(problems)} run(s) still broken")
        for p in problems:
            print(f"   run#{p.run_index}  {p.reason}  text={p.text!r}")
        return 1

    print("OK: every Thai run has cs / szCs / bidi — open it in real Word to confirm rendering.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
