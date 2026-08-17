import base64
import runpy
from pathlib import Path

import pytest
from flask import Flask

from app import app, generate_qr_data_uri, validate_url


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


@pytest.fixture
def client():
    app.config.update(TESTING=True)
    return app.test_client()


def test_home_page_displays_form(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'name="url"' in response.get_data(as_text=True)


@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/path"])
def test_valid_submission_displays_qr(client, url):
    body = client.post("/", data={"url": url}).get_data(as_text=True)
    assert "data:image/png;base64," in body
    assert url in body


@pytest.mark.parametrize("url", ["", "example.com", "ftp://example.com", "https://"])
def test_invalid_submission_displays_error_without_qr(client, url):
    body = client.post("/", data={"url": url}).get_data(as_text=True)
    assert 'class="error"' in body
    assert "data:image/png;base64," not in body


def test_submitted_html_is_escaped(client):
    url = "https://example.com/?q=<script>alert(1)</script>"
    body = client.post("/", data={"url": url}).get_data(as_text=True)
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in body


def test_generation_failure_returns_generic_error(client, monkeypatch):
    def fail_generation(_url):
        raise RuntimeError("sensitive internal detail")

    monkeypatch.setattr("app.generate_qr_data_uri", fail_generation)
    body = client.post("/", data={"url": "https://example.com"}).get_data(as_text=True)
    assert "QR Code 產生失敗，請稍後再試。" in body
    assert "sensitive internal detail" not in body


def test_direct_startup_disables_debug_mode(monkeypatch):
    run_calls = []

    def capture_run(self, *args, **kwargs):
        run_calls.append(kwargs)

    monkeypatch.setattr(Flask, "run", capture_run)
    runpy.run_path(Path(__file__).parents[1] / "app.py", run_name="__main__")

    assert run_calls == [{"debug": False}]
