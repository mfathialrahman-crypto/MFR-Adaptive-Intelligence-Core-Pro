# Security Policy

## Supported Versions
Security fixes target the current maintained development line. Verify the exact release and commit deployed.

## Reporting a Vulnerability
Do not publish exploit details, credentials, tokens, personal data, or working proof-of-concept code in a public issue.
Use GitHub private vulnerability reporting or a private security advisory if enabled. If unavailable, contact the repository owner privately before sharing sensitive details.

## Secrets
- Never commit API keys, access tokens, passwords, private keys, recovery codes, or production data.
- Store runtime secrets only in GitHub Actions secrets or an external secret manager, using the narrowest scope.
- Rotate any secret suspected of exposure; deleting it from the latest commit is insufficient.
- Never print secrets in CI logs, test output, or issue comments.

## Change and Release Safety
- A passing test suite is not a security certification.
- Separately review authentication, authorization, serialization, file access, dependencies, CI workflows, and release automation.
- Verify the exact commit SHA and release artifact before deployment.
