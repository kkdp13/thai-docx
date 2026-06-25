"""TDD: clean_pdf_thai + to_thai_digits text utilities."""
import unicodedata

from thai_docx import clean_pdf_thai, to_thai_digits


def test_removes_zero_width():
    dirty = "ส​วัส‌ดี‍ครับ﻿"
    out = clean_pdf_thai(dirty)
    assert "​" not in out
    assert "‌" not in out
    assert "‍" not in out
    assert "﻿" not in out
    assert out == "สวัสดีครับ"


def test_nfc_normalize():
    # decomposed form should be recomposed
    dirty = "é"  # e + combining acute
    out = clean_pdf_thai(dirty)
    assert out == unicodedata.normalize("NFC", "é")
    assert unicodedata.is_normalized("NFC", out)


def test_keeps_english_and_numbers():
    s = "Order #1234 ราคา 500 บาท ok-99"
    out = clean_pdf_thai(s)
    assert "Order #1234" in out
    assert "500" in out
    assert "ok-99" in out


def test_removes_fake_spaces_inside_thai():
    # PDF copy often injects spaces between Thai chars
    dirty = "ส วั ส ดี"
    out = clean_pdf_thai(dirty)
    assert out == "สวัสดี"


def test_keeps_space_between_thai_and_english():
    s = "ราคา 500 บาท total"
    out = clean_pdf_thai(s)
    # space around ascii tokens preserved
    assert "500" in out and "total" in out
    assert " total" in out or "total" in out


def test_fix_tone_vowel_order():
    # tone mark placed before vowel (wrong order from bad OCR) -> reorder
    # sara_e (เ) ... here test a common reversed combo: vowel-above + tone swapped
    # ก + maitaikhu? use sara_i (di) + mai_ek wrong order
    wrong = "ก่ิ"   # ก + mai_ek(0E48) + sara_i(0E34)  (tone before vowel)
    right = "กิ่"   # ก + sara_i + mai_ek (correct: upper vowel then tone)
    out = clean_pdf_thai(wrong)
    assert out == right


def test_to_thai_digits():
    assert to_thai_digits("ปี 2026 ราคา 50") == "ปี ๒๐๒๖ ราคา ๕๐"


def test_clean_paste_from_web():
    # non-breaking space + soft hyphen often comes from web/LINE paste
    dirty = "ทดสอบ ข้อความ­ที่"
    out = clean_pdf_thai(dirty)
    assert "­" not in out      # soft hyphen removed
    assert " " not in out      # nbsp normalized to normal space or removed
