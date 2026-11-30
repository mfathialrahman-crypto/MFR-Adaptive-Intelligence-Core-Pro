# Security

## Supported versions

| Version | Supported |
|---------|-----------|
| 2.2.x+pro | Yes |

## Reporting a vulnerability

Please open a private security advisory on GitHub or email the maintainer listed in pyproject.toml.

Do not open public issues for undisclosed vulnerabilities.

## Notes

- This package has no network calls, no secrets, and no external dependencies.
- Input JSON is parsed with the standard library; validate untrusted input before use in production.
- Fingerprints are SHA-256 of the report payload for integrity checking.
