# Release Checklist — "What every app / open-source project needs to ship"

A reusable checklist for releasing software (especially an open-source library).
It is written generically; **thai-docx** is used as the worked example for each
item so you can see what "done" looks like in practice. Copy this file into any
project and tick the boxes.

> Rule of thumb: a stranger should be able to *find*, *install*, *use*, *trust*,
> and *contribute to* the project without talking to you.

---

## 1. Documentation

- [ ] **README.md** — what it is, why it exists, install, a runnable quick start,
      a usage section, and a disclaimer if there are limits to trust.
      *(thai-docx: `README.md` — pitch, install, one-line quick start, disclaimer
      about font licensing and "draft only" output.)*
- [ ] **Detailed setup / usage guide** — every public function with an example,
      requirements table, virtualenv steps.
      *(thai-docx: `docs/SETUP.md`.)*
- [ ] **API / skill reference** — a table of every public symbol.
      *(thai-docx: `SKILL.md` — Quick Reference table.)*
- [ ] **Badges** — license, supported Python versions, CI status, (optionally)
      PyPI version. Put them at the top of the README.
- [ ] **Screenshot / demo** — for anything with visible output, show a before /
      after. *(thai-docx: before/after of floating tone marks vs. fixed — TODO,
      needs a Word screenshot.)*

## 2. License & legal

- [ ] **LICENSE** file at repo root. Pick deliberately — MIT/Apache-2.0 for
      permissive utilities, GPL for copyleft.
      *(thai-docx: **MIT**, © 2026 kkdp13 / BagIdea.)*
- [ ] **License declared in package metadata** (`pyproject.toml` /
      `package.json`) and it matches the LICENSE file.
      *(thai-docx: `license = { text = "MIT" }`.)*
- [ ] **Disclaimer** for anything used in legal / medical / financial / safety
      contexts. *(thai-docx: output is a *draft*; a human must review wording and
      legal correctness. Font embedding is the user's license responsibility.)*
- [ ] **Third-party / asset licenses** documented (fonts, images, datasets).

## 3. Versioning

- [ ] **Semantic Versioning (SemVer)** — `MAJOR.MINOR.PATCH`. Start at `0.1.0`
      for a first public-but-unstable release.
      *(thai-docx: `version = "0.1.0"` in `pyproject.toml` and `__version__`.)*
- [ ] **Single source of truth** for the version (avoid drift between
      `pyproject.toml` and `__init__.__version__`).
- [ ] **CHANGELOG.md** in [Keep a Changelog] format, newest on top, with an
      `[Unreleased]` section. *(thai-docx: `CHANGELOG.md`, `v0.1.0`.)*

## 4. Tests & CI

- [ ] **Automated tests** covering the core behaviour.
      *(thai-docx: 42 pytest tests, built TDD against real `.docx` XML.)*
- [ ] **CI runs the tests on every push and PR**, across the supported runtime
      matrix. *(thai-docx: `.github/workflows/ci.yml`, Python 3.9–3.13.)*
- [ ] **Green build** before tagging a release.
- [ ] **Domain-specific verification** beyond unit tests where the runtime
      differs from the test environment. *(thai-docx: `verify-thai-docx` scanner
      + a manual "open in real Microsoft Word" checklist — LibreOffice/web
      previews lie about Thai shaping.)*

## 5. Repo hygiene

- [ ] **.gitignore** appropriate to the stack (build artifacts, venv, caches,
      OS files). *(thai-docx: Python + venv + temp `.docx` + `.DS_Store`.)*
- [ ] **No secrets, no large binaries, no generated files** committed.
- [ ] **Clean, descriptive commit history** with a meaningful messages.

## 6. Contribution & community

- [ ] **CONTRIBUTING.md** — how to set up, the bar for a PR (run the tests, show
      results, don't claim "should work"), code style.
      *(thai-docx: `CONTRIBUTING.md`.)*
- [ ] **SECURITY.md** — how to report a vulnerability privately, supported
      versions. *(thai-docx: `SECURITY.md`.)*
- [ ] **Issue templates** — bug report + feature request.
      *(thai-docx: `.github/ISSUE_TEMPLATE/`.)*
- [ ] **Pull request template**. *(thai-docx:
      `.github/PULL_REQUEST_TEMPLATE.md`.)*
- [ ] **CODE_OF_CONDUCT.md** *(optional, recommended for projects expecting
      outside contributors — e.g. Contributor Covenant).*

## 7. Examples

- [ ] **examples/** with at least one script that runs end-to-end and proves the
      core value. *(thai-docx: `examples/quickstart.py` — builds a Thai `.docx`,
      enforces, then verifies.)*

## 8. Packaging & distribution

- [ ] **Build metadata complete** — name, description, readme, authors,
      keywords, classifiers, dependencies pinned sensibly, entry points.
      *(thai-docx: `pyproject.toml` with `verify-thai-docx` console script.)*
- [ ] **Builds cleanly** — `python -m build` produces an sdist + wheel with no
      errors.
- [ ] **(Optional) Publish to the package registry** — PyPI for Python. Test on
      TestPyPI first; use API tokens / trusted publishing, never a password.

## 9. Release act

- [ ] **Bump version** + move CHANGELOG `[Unreleased]` into a dated version
      section.
- [ ] **Tag the release** — annotated, SemVer-prefixed: `git tag -a v0.1.0 -m
      "v0.1.0"` then `git push --tags`.
- [ ] **Create a GitHub Release** from the tag, with the changelog section as the
      notes. Attach build artifacts if relevant.
- [ ] **Announce** where your users are (only after the above is green).

---

## Quick "is it release-ready?" gate

```
README ✓  LICENSE ✓  CHANGELOG ✓  CONTRIBUTING ✓  SECURITY ✓
tests pass ✓  CI green ✓  .gitignore ✓  setup/usage docs ✓  examples ✓
issue/PR templates ✓  version bumped ✓  tag + GitHub Release ✓
(optional) PyPI ✓  code of conduct ✓  badges ✓  screenshot/demo ✓  disclaimer ✓
```

[Keep a Changelog]: https://keepachangelog.com/en/1.1.0/
