# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-06-25

First public release.

### Added

- **`enforce_thai(doc, ...)`** — fills the complex-script properties
  (`w:cs`, `w:szCs`, `w:bCs`, `w:iCs`, `w:lang w:bidi`) on every run, plus at the
  style and `docDefaults` (`w:rPrDefault`) levels, so Thai stops floating /
  shrinking and bold/italic apply. Idempotent. Covers body, tables,
  header/footer, footnotes, endnotes, text boxes and numbering.
- **`set_thai_run(run, ...)`** — split font/size between the Thai (`cs`) and
  Latin (`ascii`/`hAnsi`) slots in a single mixed run.
- **`enforce_thai_file(in_path, out_path, ...)`** — repair an existing `.docx`
  with an overwrite guard and atomic write so a client file is never clobbered.
- **`clean_pdf_thai(text)`** — NFC-normalise, strip zero-width / soft-hyphen,
  reorder swapped tone/vowel marks, and drop fake PDF spaces; keeps
  English/numbers/URLs.
- **`to_thai_digits(text)`** — map `0-9` to `๐-๙`.
- **`insert_thai_breaks(doc)`** — insert U+200B at Thai word boundaries
  (requires `pythainlp`; gracefully warns and skips if absent).
- **`fix_line_spacing(doc, min_pt=...)`** — switch the line rule to "At least"
  so tall Thai stacks are not clipped (schema-order safe; no Word recover
  prompt).
- **`apply_thai_gov_layout(doc)`** — A4, ระเบียบสารบรรณ margins, TH Sarabun New
  16pt on Normal.
- **`fill_template(doc, mapping)`** — replace `{{key}}` placeholders while
  preserving the Thai font of the run.
- **`embed_fonts(doc, {family: paths})`** — embed obfuscated, byte-exact
  TrueType fonts so the file renders the same on machines without the font.
- **`verify-thai-docx`** CLI scanner — inspects raw OOXML across all parts;
  exits non-zero if any Thai run lacks `cs`/`szCs`/`bidi`. Usable as a CI gate.
- Test suite of 42 tests built TDD against real `.docx` XML.

### Known limitations

- National crest (ครุฑ) / letterhead block in `apply_thai_gov_layout` is
  scaffolded only (needs an image asset and a chosen document class).
- No PDF-render verification — that would require headless Word/LibreOffice, and
  LibreOffice misreports Thai shaping, so it cannot be the source of truth.
  Verify the final document in real Microsoft Word (see
  `docs/SETUP.md` pre-delivery checklist).

[Unreleased]: https://github.com/kkdp13/thai-docx/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/kkdp13/thai-docx/releases/tag/v0.1.0
