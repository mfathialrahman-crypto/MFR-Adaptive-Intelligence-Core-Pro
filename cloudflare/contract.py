"""Small, deterministic HTTP contract around the existing Core Pro engine.

This module has no Cloudflare SDK dependency so the contract can be tested on
ordinary CPython before it is loaded by a Python Worker.
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from mfr_core_pro import analyze_json, validate_analysis_report
from version import VERSION

MAX_REQUEST_BYTES = 64 * 1024
JSON_MEDIA_TYPE = "application/json"

JsonObject = Dict[str, Any]
HttpResult = Tuple[int, JsonObject]


def health_payload() -> JsonObject:
    """Return non-sensitive service metadata only."""
    return {
        "status": "ok",
        "service": "mfr-adaptive-intelligence-core-pro",
        "api_version": "v1",
        "engine_version": VERSION,
    }


def _declared_content_length(content_length: str) -> int:
    """Parse a prevalidated decimal length without large-integer conversion risk."""
    return int(content_length.strip().lstrip("0") or "0")


def validate_request_metadata(
    content_type: Optional[str], content_length: Optional[str]
) -> Optional[HttpResult]:
    """Validate headers before the Worker reads the request body.

    Unknown-length (for example, chunked) request bodies are rejected so the
    Worker never calls request.text() without a trustworthy pre-read size cap.
    """
    media_type = (content_type or "").split(";", 1)[0].strip().lower()
    if media_type != JSON_MEDIA_TYPE:
        return 415, {"error": "unsupported_media_type"}

    if content_length is None or not content_length.strip():
        return 411, {"error": "content_length_required"}

    normalized_length = content_length.strip()
    if not normalized_length.isascii() or not normalized_length.isdigit():
        return 400, {"error": "invalid_content_length"}

    significant_length = normalized_length.lstrip("0") or "0"
    # Compare digit counts first. Avoid int() on attacker-controlled,
    # arbitrarily long header values (and Python's integer-string limit).
    if len(significant_length) > len(str(MAX_REQUEST_BYTES)):
        return 413, {"error": "request_too_large", "max_bytes": MAX_REQUEST_BYTES}

    declared_length = int(significant_length)
    if declared_length > MAX_REQUEST_BYTES:
        return 413, {"error": "request_too_large", "max_bytes": MAX_REQUEST_BYTES}

    return None


def analyze_request(
    body: str,
    content_type: Optional[str] = JSON_MEDIA_TYPE,
    content_length: Optional[str] = None,
) -> HttpResult:
    """Validate a bounded JSON request and execute the canonical Core Pro engine."""
    metadata_error = validate_request_metadata(content_type, content_length)
    if metadata_error is not None:
        return metadata_error

    try:
        actual_length = len(body.encode("utf-8"))
    except UnicodeEncodeError:
        return 400, {"error": "invalid_request_encoding"}

    if actual_length > MAX_REQUEST_BYTES:
        return 413, {"error": "request_too_large", "max_bytes": MAX_REQUEST_BYTES}

    if content_length is not None:
        if _declared_content_length(content_length) != actual_length:
            return 400, {"error": "content_length_mismatch"}

    try:
        report = analyze_json(body)
    except (TypeError, ValueError):
        return 400, {"error": "invalid_request"}
    except Exception:
        # Keep internal exception details and request data out of the response.
        return 500, {"error": "analysis_failed"}

    try:
        violations = validate_analysis_report(report)
    except Exception:
        return 500, {"error": "report_validation_failed"}

    if violations:
        # Never return raw model/evidence content or internal validation details.
        return 500, {"error": "report_validation_failed"}

    return 200, report
