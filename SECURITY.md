# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.2.x+pro | Yes |
| < 2.2 | Best-effort |

## Reporting a Vulnerability

Open a private security advisory on GitHub or email the maintainer.
Do not open a public issue for sensitive reports.
Do not publish exploit details, credentials, tokens, personal data, or working proof-of-concept code in a public issue.

Use GitHub private vulnerability reporting or a private security advisory if enabled. If unavailable, contact the repository owner privately before sharing sensitive details.

## Principles

- No secrets in the repository or logs.
- Input validation and size limits on all CLI/JSON paths.
- Deterministic analysis only; no network calls at runtime.
- Keep the dependency surface at zero for the runtime package.
- Store runtime secrets only in GitHub Actions secrets or an external secret manager, using the narrowest scope.
- Rotate any secret suspected of exposure; deleting it from the latest commit is insufficient.
- Never print secrets in CI logs, test output, or issue comments.

## Change and Release Safety

- A passing test suite is not a security certification.
- Separately review authentication, authorization, serialization, file access, dependencies, CI workflows, and release automation.
- Verify the exact commit SHA and release artifact before deployment.
