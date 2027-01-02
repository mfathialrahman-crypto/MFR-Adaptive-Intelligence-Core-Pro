import pytest

from scamshield import assess_url


def test_clean_https_url_has_no_static_indicators():
    result = assess_url("https://example.com/path")
    assert result.verdict == "NO_STATIC_INDICATORS"
    assert result.indicators == ()
    assert "does not mean the URL is safe" in result.limitations[-1]


@pytest.mark.parametrize("url,indicator", [
    ("http://example.com", "unencrypted_http"),
    ("https://user:pass@example.com", "userinfo_in_authority"),
    ("https://192.0.2.10/login", "ip_literal_host"),
    ("https://xn--e1afmkfd.example", "punycode_label"),
    ("https://a.b.c.d.e.example", "deep_subdomain"),
    ("https://login.example.com", "sensitive_term_in_subdomain"),
    ("https://bit.ly/abc", "known_shortener_domain"),
    ("https://example.com:8443", "nonstandard_port"),
])
def test_expected_warning_indicators(url, indicator):
    result = assess_url(url)
    assert result.verdict == "REVIEW_REQUIRED"
    assert indicator in result.indicators


def test_unicode_hostname_is_idna_normalized():
    result = assess_url("https://пример.рф")
    assert result.hostname.startswith("xn--")
    assert "punycode_label" in result.indicators


@pytest.mark.parametrize("value", ["", " ", None, 17])
def test_rejects_empty_or_non_string(value):
    with pytest.raises(ValueError):
        assess_url(value)


@pytest.mark.parametrize("url", [
    "ftp://example.com", "https:///missing-host", "https://bad host.test",
    "https://example.com:99999", "https://example.com/\nheader",
])
def test_rejects_malformed_or_unsupported_urls(url):
    with pytest.raises(ValueError):
        assess_url(url)


def test_rejects_oversized_input():
    with pytest.raises(ValueError, match="exceeds"):
        assess_url("https://example.com/" + "a" * 2050)


def test_output_is_json_friendly():
    result = assess_url("https://bit.ly/a").to_dict()
    assert isinstance(result["indicators"], list)
    assert isinstance(result["limitations"], list)


def test_ipv6_literal_is_supported_and_flagged():
    result = assess_url("https://[2001:db8::1]/login")
    assert result.hostname == "2001:db8::1"
    assert "ip_literal_host" in result.indicators


def test_output_redacts_userinfo_path_query_and_fragment():
    result = assess_url("https://alice:secret@example.com/path/token?key=secret#frag")
    assert result.normalized_url == "https://example.com/"
    assert "secret" not in result.normalized_url
