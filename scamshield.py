"""Deterministic, offline URL triage for the SCAMSHIELD AI prototype.

This module flags review indicators only. It does not determine that a URL is
malicious, query reputation services, fetch pages, or follow redirects.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import ipaddress
import re
from urllib.parse import urlsplit

MAX_URL_LENGTH = 2048
MAX_HOST_LENGTH = 253
SHORTENER_DOMAINS = frozenset({
    "bit.ly", "t.co", "tinyurl.com", "cutt.ly", "rebrand.ly", "is.gd",
})
SENSITIVE_HOST_TERMS = frozenset({
    "account", "auth", "bank", "confirm", "login", "secure", "support",
    "update", "verify", "wallet",
})
_LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


@dataclass(frozen=True)
class UrlAssessment:
    normalized_url: str
    hostname: str
    verdict: str
    indicators: tuple[str, ...]
    limitations: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["indicators"] = list(self.indicators)
        result["limitations"] = list(self.limitations)
        return result


def _normalize_hostname(hostname: str) -> str:
    """Return a lowercase IDNA ASCII hostname or a compressed IP literal."""
    host = hostname.rstrip(".").lower()
    if not host or len(host) > MAX_HOST_LENGTH:
        raise ValueError("invalid hostname length")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None:
        return address.compressed
    try:
        ascii_host = host.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ValueError("invalid internationalized hostname") from exc
    if len(ascii_host) > MAX_HOST_LENGTH:
        raise ValueError("invalid hostname length")
    labels = ascii_host.split(".")
    if any(not _LABEL_RE.fullmatch(label) for label in labels):
        raise ValueError("invalid hostname label")
    return ascii_host


def assess_url(raw_url: str) -> UrlAssessment:
    """Assess a URL for explainable static warning indicators.

    Raises ValueError for malformed, unsupported, or oversized input.
    A clean result means only that this small rule set found no indicator.
    """
    if not isinstance(raw_url, str):
        raise ValueError("URL must be a string")
    value = raw_url.strip()
    if not value:
        raise ValueError("URL must be non-empty")
    if len(value) > MAX_URL_LENGTH:
        raise ValueError(f"URL exceeds {MAX_URL_LENGTH} characters")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise ValueError("URL contains control characters")
    if any(ch.isspace() for ch in value):
        raise ValueError("URL must not contain whitespace")

    try:
        parts = urlsplit(value)
        scheme = parts.scheme.lower()
        if scheme not in {"http", "https"}:
            raise ValueError("only http and https URLs are supported")
        if not parts.netloc or not parts.hostname:
            raise ValueError("URL must include a hostname")
        port = parts.port
    except ValueError as exc:
        raise ValueError(f"invalid URL: {exc}") from exc

    hostname = _normalize_hostname(parts.hostname)
    indicators: list[str] = []
    if parts.username is not None or parts.password is not None:
        indicators.append("userinfo_in_authority")

    try:
        ipaddress.ip_address(hostname)
    except ValueError:
        pass
    else:
        indicators.append("ip_literal_host")

    labels = hostname.split(".")
    if any(label.startswith("xn--") for label in labels):
        indicators.append("punycode_label")
    if len(labels) >= 5:
        indicators.append("deep_subdomain")
    if any(term in labels[:-1] for term in SENSITIVE_HOST_TERMS):
        indicators.append("sensitive_term_in_subdomain")
    if hostname in SHORTENER_DOMAINS:
        indicators.append("known_shortener_domain")
    if port is not None and port not in {80, 443}:
        indicators.append("nonstandard_port")
    if scheme == "http":
        indicators.append("unencrypted_http")

    # Return origin only: never echo userinfo, path tokens, query parameters, or fragments.
    host_for_url = f"[{hostname}]" if ":" in hostname else hostname
    authority = f"{host_for_url}:{port}" if port is not None else host_for_url
    normalized = f"{scheme}://{authority}/"

    return UrlAssessment(
        normalized_url=normalized,
        hostname=hostname,
        verdict="REVIEW_REQUIRED" if indicators else "NO_STATIC_INDICATORS",
        indicators=tuple(indicators),
        limitations=(
            "Static heuristics only; indicators are not proof of fraud.",
            "No DNS, TLS certificate, reputation, page-content, or redirect checks were performed.",
            "NO_STATIC_INDICATORS does not mean the URL is safe.",
        ),
    )
