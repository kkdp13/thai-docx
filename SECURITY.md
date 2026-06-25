# Security Policy

## Supported versions

This project is at an early stage. Security fixes are applied to the latest
released version on the `main` branch.

| Version | Supported |
|---|---|
| 0.1.x   | ✅ |
| < 0.1.0 | ❌ |

## Reporting a vulnerability

**Please do not open a public issue for security problems.**

Instead, report privately via one of:

- **GitHub private vulnerability reporting** — on
  <https://github.com/kkdp13/thai-docx>, go to the **Security** tab →
  **Report a vulnerability**.
- If that is unavailable, open a GitHub issue titled `security: contact request`
  **without any details** and a maintainer will arrange a private channel.

When reporting, please include:

- a description of the issue and its impact,
- steps to reproduce (a minimal `.docx` or code snippet if relevant),
- the version of thai-docx and Python you used.

## Scope notes

thai-docx parses and writes Office Open XML and can **embed font files** you
supply. Be aware that:

- Opening or repairing an **untrusted `.docx`** runs it through python-docx /
  lxml XML parsing — treat unknown files with the same caution as any other
  untrusted input.
- `embed_fonts` writes whatever font bytes you pass in. Only embed font files
  you trust and whose license permits embedding.

## Response

We aim to acknowledge a valid report within a reasonable time, agree on a fix
and disclosure timeline, and credit reporters who wish to be credited.
