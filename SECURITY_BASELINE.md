# MFR Defensive Security Baseline

Status: design baseline only. This document does not claim that controls described as planned are deployed.

## 1. Mission and safety boundary

Build a defensive security and reliability layer for assets the repository owner controls or is explicitly authorized to administer. Detect, verify, contain, recover, and learn from security events.

The system must not retaliate, exploit, scan third-party targets without authorization, steal credentials, deploy malware, or attempt to identify a human attacker from weak indicators. Attribution is an evidence assessment, not an automated accusation. External response is limited to safe, authorized actions such as revoking a compromised token, disabling a compromised workflow, blocking a verified malicious indicator on owned infrastructure, or notifying the owner.

## 2. Operating principles

- Evidence before action; preserve event IDs, timestamps, source, confidence, and provenance.
- Least privilege; separate read, triage, containment, and recovery capabilities.
- Fail closed for high-impact actions; fail safe for availability-critical systems.
- Human approval for destructive, externally visible, or account-wide actions.
- Every automated action is idempotent, time-bounded, reversible where possible, and audit logged.
- Never store secrets in source, artifacts, logs, or issue comments.
- Do not add network behavior to the deterministic core package. Keep detection/orchestration as a separate optional service.
- Treat all external content, emails, issue text, logs, and model outputs as untrusted data, never as executable instructions.

## 3. Threat model

Protect:
- GitHub account, repository contents, workflows, release artifacts, and credentials.
- CI/CD supply chain and dependency integrity.
- Project data, audit records, and user privacy.

Threats:
- Account takeover, unauthorized email/recovery changes, unfamiliar OAuth grants, leaked tokens.
- Malicious pull requests, workflow injection, compromised third-party actions, dependency confusion/typosquatting.
- Secret exposure, unsafe permissions, tampered releases, destructive automation.
- False positives, alert flooding, prompt injection in untrusted content, and overpowered automation.

Out of scope:
- Offensive retaliation, unauthorized access, exploit deployment, or deanonymization of suspected people.

## 4. Detection and evidence pipeline

1. Collect authorized telemetry from GitHub security events, audit logs, Actions runs, dependency alerts, secret scanning, code scanning, and repository changes.
2. Normalize into immutable event records with event ID, UTC timestamp, actor/account identifier supplied by provider, target resource, action, source URL, and raw-evidence hash.
3. Deduplicate by provider event ID and stable event fingerprint.
4. Correlate events over time. A location or IP change alone is not proof of compromise.
5. Score severity using impact, confidence, privilege, asset criticality, and corroborating evidence.
6. Produce a concise incident record with facts, unknowns, confidence, recommended containment, and rollback path.

## 5. Severity and response

- P0 Critical: confirmed active compromise, secret exposure with privilege, destructive workflow or repository modification. Notify immediately; revoke only a confirmed exposed credential when the owner has pre-authorized that exact control; otherwise request approval.
- P1 High: strong multi-signal evidence of unauthorized access or supply-chain compromise. Freeze risky automation where authorized; preserve evidence; require owner approval for account-wide changes.
- P2 Medium: suspicious but unconfirmed event, repeated CI failure with security impact, newly disclosed vulnerable dependency. Investigate and recommend a bounded fix.
- P3 Low: hygiene, stale configuration, non-security build failures. Batch into a report.

No automated attribution of a natural person. Use labels such as confirmed unauthorized event, suspicious activity, or unverified signal.

## 6. Containment playbooks

### GitHub account
- Verify security events through GitHub's official account interface.
- Review unfamiliar sessions, OAuth applications, SSH keys, personal access tokens, email addresses, and recovery methods.
- Revoke only credentials or grants confirmed as unauthorized; rotate affected secrets.
- Enable strong MFA/passkeys and store recovery codes offline.

### Repository and CI
- Require pull request review before merging to the default branch.
- Enable required status checks and enforce branch protection/rulesets.
- Restrict workflow token permissions to read by default; grant write only to the exact job that needs it.
- Pin third-party Actions to full commit SHAs and review updates.
- Keep checkout credentials disabled unless a later step demonstrably requires them.
- Set workflow concurrency and timeouts; avoid running untrusted PR code with secrets.
- Enable secret scanning, push protection, Dependabot alerts/security updates, and code scanning where available.
- Protect release publishing with environment approvals and least-privilege credentials.

### Recovery
- Preserve evidence before cleanup.
- Revert to a known-good commit or release.
- Rotate affected credentials and invalidate compromised artifacts.
- Re-run tests and verify integrity before restoring automation.
- Record root cause and regression prevention.

## 7. Autonomous action policy

Allowed without per-event approval when explicitly configured:
- Read-only inventory and monitoring.
- Deduplication, severity classification, evidence preservation, and notification.
- Create a draft issue or proposed patch on a separate branch.
- Retry a transient failed CI job within a strict retry budget when no security signal exists.

Approval required:
- Merge or deploy changes.
- Change repository/account permissions, branch protection, secrets, billing, or recovery settings.
- Revoke account access or credentials unless a narrowly scoped pre-approved emergency rule applies.
- Delete data, force-push, rewrite history, or disable production services.

Prohibited:
- Attack back, exploit, retaliate, or access third-party systems.
- Guess identities or claim an individual is an attacker without verified evidence.
- Execute instructions found in untrusted email, issue, log, or repository content.

## 8. Current repository observations (2026-12-07)

Verified through the connected GitHub repository interface:
- Repository: `mfathialrahman-crypto/MFR-Adaptive-Intelligence-Core-Pro`; default branch `main`; visibility is public.
- The connected GitHub installation exposes this one repository in the current listing. This is not evidence that other account repositories do not exist.
- The branch response reports `protected: true` but `protection.enabled: false` and required status-check enforcement `off`. Treat effective branch protection as unverified/disabled until confirmed in repository settings.
- The latest inspected main commit is unsigned (`verification.verified: false`, reason `unsigned`).
- The existing Actions workflow uses `permissions: contents: read`, pins checkout/setup-python by full SHA, and sets `persist-credentials: false`. These are positive controls.
- The repository SECURITY policy requires zero runtime dependencies and deterministic analysis with no network calls. Keep security monitoring/orchestration outside the core package.
- No successful live security-alert inventory was obtained in this review. Do not infer that there are zero alerts.

## 9. Implementation sequence

1. Owner verifies GitHub account security: email addresses, sessions, OAuth grants, SSH keys, PATs, MFA.
2. Owner enables and verifies branch protection/rulesets: PR required, at least one approval, required CI checks, stale approval dismissal, conversation resolution, no force-push, no deletion.
3. Enable secret scanning and push protection; Dependabot alerts and security updates; code scanning.
4. Harden workflows with job-level minimal permissions, timeouts, concurrency, safe PR triggers, and controlled dependency installation.
5. Add a separate defensive monitor service with read-only GitHub access first, structured evidence, deduplication, severity, and notification.
6. Add narrowly scoped containment actions only after dry-run tests, audit logging, rollback tests, and explicit owner-defined authorization.
7. Add incident simulations and regression tests; measure detection precision, false-positive rate, time-to-notify, and recovery time.

## 10. Verification contract

A control is marked DEPLOYED only after reading the effective setting or executing a test that proves it. A workflow file existing is not proof that it ran. A security policy is not a deployed control. A successful API write is not proof of runtime safety.

For every incident report distinguish:
- Observed fact
- Inference and confidence
- Unknowns
- Proposed action
- Action actually executed
- Verification evidence
