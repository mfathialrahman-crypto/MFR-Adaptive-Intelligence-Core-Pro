"""Private-by-default Cloudflare Python Worker adapter for Core Pro."""

from __future__ import annotations

import json
from urllib.parse import urlsplit

from workers import Response, WorkerEntrypoint

from cloudflare.contract import (
    analyze_request,
    health_payload,
    validate_request_metadata,
)


def _json_response(status: int, payload: dict) -> Response:
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
    }
    return Response(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        headers=headers,
        status=status,
    )


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        method = request.method.upper()
        path = urlsplit(request.url).path

        if path == "/healthz":
            if method != "GET":
                return _json_response(405, {"error": "method_not_allowed"})
            return _json_response(200, health_payload())

        if path != "/v1/analyze":
            return _json_response(404, {"error": "not_found"})

        if method != "POST":
            return _json_response(405, {"error": "method_not_allowed"})

        content_type = request.headers.get("content-type")
        content_length = request.headers.get("content-length")
        metadata_error = validate_request_metadata(content_type, content_length)
        if metadata_error is not None:
            status, payload = metadata_error
            return _json_response(status, payload)

        try:
            body = await request.text()
        except Exception:
            return _json_response(400, {"error": "invalid_request_body"})

        status, payload = analyze_request(body, content_type, content_length)
        return _json_response(status, payload)
