# SCAMSHIELD AI — URL Triage Prototype

**Status: prototype on a feature branch; not a deployed service and not an official Abu Dhabi Police solution.**

## Problem alignment

The November 2026 SCAMSHIELD AI challenge brief focused on detecting fraudulent links and websites used in cybercrime and financial fraud, including links surfaced in search results and Maps. The hackathon registration and event dates have passed; this implementation is a reusable research prototype, not a late submission.

## Implemented in this branch

- Offline parsing of HTTP/HTTPS URLs.
- Input bounds and control/whitespace rejection.
- IDNA hostname normalization and IPv4/IPv6 literal recognition.
- Explainable indicators: URL userinfo, IP-literal host, punycode label, deep subdomain, sensitive term in a subdomain, known shortener host, non-standard port, and plain HTTP.
- Output redacts userinfo, path, query, and fragment by returning the origin only.
- Explicit limitations in every result.

## Safety contract

- REVIEW_REQUIRED means a human should review the URL; it is not a fraud verdict.
- NO_STATIC_INDICATORS does not mean safe.
- No network requests, DNS lookups, certificate checks, reputation feeds, crawling, redirect following, or browser automation.
- No user reports, personal data, credentials, or real suspicious URLs are stored.
- No automatic blocking, takedown, reporting, or contact with any authority.
- Use synthetic URLs and reserved example IP ranges in tests.

## Known gaps before any serious evaluation

1. No lexical brand-impersonation or edit-distance model; naive matching would create false positives.
2. No search-engine or Maps ingestion adapter.
3. No reputation or passive DNS source, because none is configured or approved.
4. No labelled UAE phishing dataset, so precision, recall, F1, and false-positive rate are unknown.
5. No adversarial evaluation for homoglyphs, URL parser differentials, nested redirects, or internationalized domain edge cases.
6. No integration into a user-facing workflow or Guardian.

## Next acceptance gates

- Independent security review of parser edge cases and URL canonicalization.
- Synthetic and curated, legally usable test corpus with documented labels.
- Measure precision/recall and false-positive rate before selecting thresholds.
- Add source provenance and timestamp for any future external evidence.
- Human review and explicit owner approval before any block/report action.
- Keep all integrations read-only until separately authorized.

## Verification in the authoring sandbox

pytest -q: 23 passed. compileall: passed. mypy --strict was not run because mypy is not installed in the authoring sandbox. These are local prototype checks, not GitHub Actions results.
