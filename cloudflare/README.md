# Core Pro on Cloudflare Workers — private deployment scaffold

## Purpose

This adapter runs the existing `mfr_core_pro.analyze_json()` engine inside a Cloudflare Python Worker. It is an API adapter, not a replacement engine. The adapter has no database, queue, object-storage binding, AI inference binding, or persistent evidence store.

## Endpoints

- `GET /healthz`: returns service name, API version, and Core Pro engine version only.
- `POST /v1/analyze`: accepts one JSON `IntelligenceRecord`, calls the canonical Core Pro engine, validates the generated report, and returns the report.

The adapter rejects non-JSON media types, missing or malformed `Content-Length` headers, requests larger than 64 KiB, length mismatches, malformed records, and invalid report schemas. Requests without a declared length (including chunked/unknown-length bodies) receive HTTP 411 before the Worker reads the body. This deliberate constraint makes the 64 KiB application limit enforceable before buffering. Responses use `Cache-Control: no-store`. Request bodies and raw evidence are not written to storage and are not logged by this code.

## Local development

Requirements: Node.js, `uv`, and Python 3.12 for the Cloudflare toolchain. The existing engine package remains zero-dependency; Cloudflare tooling is isolated in the `cloudflare` dependency group.

```bash
uv sync --group cloudflare
npm install --no-save --no-package-lock wrangler@latest
python scripts/prepare_cloudflare_worker.py
uv run --group cloudflare pywrangler dev
```

The preparation script copies the canonical root `mfr_core_pro.py` and `version.py` into the Worker directory for Cloudflare's source bundler. These generated copies are ignored by Git and refreshed on each build; the root modules remain the only maintained source.

The API contract and configuration regression tests run under the repository's regular pytest matrix:

```bash
python -m pytest test_mfr_core_pro.py test_cloudflare_contract.py -v
```

## Deployment gates — intentionally not completed by this scaffold

1. Connect the intended Cloudflare account and confirm account ownership and the target zone/domain.
2. Create a Cloudflare Access self-hosted application for the exact API hostname. Access policies are deny-by-default; create a narrowly scoped Allow policy for the owner's verified identity and require MFA. Do not create a public route before this is tested.
3. Add the Worker custom domain or route only after the Access application is active and verified. This scaffold deliberately sets `workers_dev: false`, disables preview URLs, and contains no route or custom domain.
4. Create a dedicated Cloudflare API token with only the account-scoped Workers edit permission required by deployment, a short expiry, and optional source-IP restriction where practical. Never use the Global API Key.
5. Store `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` only in the protected GitHub Actions environment secrets. Never commit them or paste them into chat. A manual, environment-gated deploy workflow should be enabled only after the account and Access policy have been verified.
6. Run an authenticated smoke test through Cloudflare Access, verify unauthenticated requests are denied, and measure CPU time and latency before considering production.

## Plan and runtime limits

The Cloudflare Workers Free plan documents a 10 ms CPU limit per request, 128 MB memory, and a daily request quota. Python Workers execute through Pyodide in a V8 isolate. The Core Pro engine has not yet been benchmarked in that runtime; do not assume it fits the Free CPU budget. Workers Paid has a $5/month minimum. No paid upgrade is authorized by this repository change.

Cloudflare Tunnel is not required when the API itself runs on Workers. Tunnel is appropriate only if this Worker later needs to reach an existing private origin; it provides outbound-only connectivity and avoids opening inbound ports. Private-origin access would need a separate design and approval.

## Security boundaries

- No public `workers.dev` endpoint, preview URL, custom domain, or route is enabled by this scaffold.
- No CORS allowlist is configured; browser cross-origin access is not enabled by default.
- No identity claim is trusted by the Worker itself. Cloudflare Access must enforce authentication at the edge before a route is attached.
- No evidence text is persisted, and no request body is emitted to logs.
- No deployment, account mutation, DNS change, Worker publication, or paid-plan activation has been performed by this commit.
