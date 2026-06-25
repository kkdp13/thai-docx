# Contributing to thai-docx

Thanks for helping make Thai render correctly in Word. Contributions are
welcome — bug reports, fixes, tests, docs, and new features.

## Ground rules

1. **Verify with `pytest` before opening a PR.** Every PR must pass the full
   test suite locally.
2. **Show the result, don't claim it.** Do not write "this should work" or "this
   probably fixes it." Paste the actual `pytest` output, the scanner output, or
   the XML diff that proves the behaviour. The whole point of this library is
   that Thai docx bugs are invisible in previews — so evidence, not assertion.
3. **Add a test for every behaviour change.** This project was built TDD: write
   a test that opens a real `.docx`, inspects the OOXML, and fails *before* your
   fix. A bug fix without a regression test will be asked for one.
4. **Don't trust previews.** LibreOffice and web/Google viewers shape Thai
   themselves and hide the bug. Verify against the raw XML (the `verify-thai-docx`
   scanner) and, for anything user-facing, in **real Microsoft Word**.

## Development setup

```bash
git clone https://github.com/kkdp13/thai-docx.git
cd thai-docx

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -e ".[dev]"            # python-docx + lxml + pytest + pythainlp
python -m pytest -q                # all tests should pass
```

## Running the checks

```bash
python -m pytest -q                # unit tests
verify-thai-docx ./some_output/    # scanner / CI gate (exit 0 = clean)
```

## Style

- Match the **existing code style**: small focused modules under
  `src/thai_docx/`, private helpers prefixed `_` (e.g. `_runs.py`, `_xml.py`),
  docstrings explaining the *OOXML reason* for a change (Word reads `w:bCs`, not
  `w:b`, for complex scripts — say so).
- Keep public API changes reflected in **both** `README.md` and `SKILL.md`
  (Quick Reference table) and in `docs/SETUP.md`.
- Update `CHANGELOG.md` under `[Unreleased]` for any user-visible change.
- Keep functions **idempotent** where the existing ones are (`enforce_thai` can
  be called repeatedly without changing the result).

## Pull request flow

1. Branch off `main`.
2. Make the change + add/adjust tests.
3. Run `pytest` and the scanner; confirm green.
4. Update docs + `CHANGELOG.md` `[Unreleased]`.
5. Open the PR using the template; paste your test output.

## Reporting bugs / requesting features

Use the issue templates under
[`.github/ISSUE_TEMPLATE/`](./.github/ISSUE_TEMPLATE/). For a rendering bug,
attach (or describe) a minimal `.docx` and say which **Microsoft Word version**
you saw it in — not a LibreOffice/web preview.

## Security

Do not file security issues in public. See [`SECURITY.md`](./SECURITY.md).
