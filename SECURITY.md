# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.2.x+pro | Yes |
| < 2.2 | Best-effort |

## Reporting a Vulnerability

Open a private security advisory on GitHub or email the maintainer.
Do not open a public issue for sensitive reports.

## Principles

- No secrets in the repository or logs.
- Input validation and size limits on all CLI/JSON paths.
- Deterministic analysis only; no network calls at runtime.
- Keep the dependency surface at zero for the runtime package.
