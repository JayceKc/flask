import base64

import pytest

from app import generate_qr_data_uri, validate_url


@pytest.mark.parametrize(
    "url", ["http://example.com", "https://example.com/path?q=1", "HTTP://example.com"]
)
def test_validate_url_accepts_http_and_https(url):
    assert validate_url(url) == (url, None)


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ("", "請輸入網址。"),
        ("example.com", "網址必須以 http:// 或 https:// 開頭。"),
        ("ftp://example.com", "網址必須以 http:// 或 https:// 開頭。"),
        ("https://", "請輸入包含有效網域的網址。"),
    ],
)
def test_validate_url_rejects_invalid_values(value, message):
    assert validate_url(value) == (None, message)


def test_generate_qr_data_uri_returns_png():
    data_uri = generate_qr_data_uri("https://example.com")
    prefix, encoded = data_uri.split(",", 1)
    assert prefix == "data:image/png;base64"
    assert base64.b64decode(encoded).startswith(b"\x89PNG\r\n\x1a\n")
