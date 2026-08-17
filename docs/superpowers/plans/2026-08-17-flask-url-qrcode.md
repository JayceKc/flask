# Flask URL QR Code Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Flask page that validates complete HTTP(S) URLs, generates QR code PNGs in memory, and displays them inline.

**Architecture:** `app.py` contains two focused helpers and one Flask route. The route renders one Jinja template, keeps images in memory as Base64 data URIs, and never visits or persists submitted URLs.

**Tech Stack:** Python 3.10+, Flask 3.1.1, qrcode 8.2, Pillow 11.3.0, pytest 8.4.1, HTML/CSS

## Global Constraints

- Accept only URLs whose normalized scheme is exactly `http` or `https` and which have a hostname.
- Never add a missing scheme, visit submitted URLs, persist data, or expose stack traces.
- Keep Jinja autoescaping enabled.
- Do not add downloads, history, copy actions, accounts, or a public image API.
- Flask's built-in server is for local development only.

## File Structure

- `app.py`: validation, in-memory QR encoding, Flask application, and `/` handler.
- `templates/index.html`: responsive form, errors, and QR result.
- `tests/test_app.py`: helper and route behavior tests.
- `requirements.txt`: pinned application and test dependencies.
- `.gitignore`: Python local artifacts.
- `README.md`: setup, test, and local-run instructions.

---

### Task 1: URL Validation and QR Core

**Files:**
- Create: `app.py`
- Create: `tests/test_app.py`
- Create: `requirements.txt`
- Create: `.gitignore`

**Interfaces:**
- Consumes: A user-supplied string.
- Produces: `validate_url(value: str) -> tuple[str | None, str | None]`; `generate_qr_data_uri(url: str) -> str`.

- [ ] **Step 1: Add the pinned environment files**

Create `requirements.txt`:

```text
Flask==3.1.1
qrcode==8.2
Pillow==11.3.0
pytest==8.4.1
```

Create `.gitignore`:

```text
.venv/
__pycache__/
.pytest_cache/
*.py[cod]
```

- [ ] **Step 2: Install dependencies**

Run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Expected: installation succeeds; `.venv/bin/pytest --version` reports 8.4.1.

- [ ] **Step 3: Write failing helper tests**

Create `tests/test_app.py`:

```python
import base64

import pytest

from app import generate_qr_data_uri, validate_url


@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/path?q=1"])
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
```

- [ ] **Step 4: Verify the tests fail**

Run: `.venv/bin/pytest tests/test_app.py -v`

Expected: collection fails because `app` or the helpers do not exist.

- [ ] **Step 5: Implement the helpers**

Create `app.py`:

```python
import base64
from io import BytesIO
from urllib.parse import urlparse

import qrcode


def validate_url(value: str) -> tuple[str | None, str | None]:
    url = value.strip()
    if not url:
        return None, "請輸入網址。"
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
    except ValueError:
        return None, "請輸入包含有效網域的網址。"
    if parsed.scheme.lower() not in {"http", "https"}:
        return None, "網址必須以 http:// 或 https:// 開頭。"
    if not hostname:
        return None, "請輸入包含有效網域的網址。"
    return url, None


def generate_qr_data_uri(url: str) -> str:
    image = qrcode.make(url)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"
```

- [ ] **Step 6: Verify the helpers pass and commit**

Run: `.venv/bin/pytest tests/test_app.py -v`

Expected: all helper cases pass.

```bash
git add .gitignore requirements.txt app.py tests/test_app.py
git commit -m "feat: add URL validation and QR generation core"
```

### Task 2: Flask Page and Error Handling

**Files:**
- Modify: `app.py`
- Modify: `tests/test_app.py`
- Create: `templates/index.html`

**Interfaces:**
- Consumes: Task 1 helpers and form field `url` sent to `GET|POST /`.
- Produces: `app: Flask`, `index()` HTML responses, and template values `url`, `error`, `qr_data_uri`.

- [ ] **Step 1: Append failing route tests to `tests/test_app.py`**

```python
from app import app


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
    assert "class=\"error\"" in body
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
```

- [ ] **Step 2: Verify route tests fail**

Run: `.venv/bin/pytest tests/test_app.py -v`

Expected: import or requests fail because the Flask app, `/`, and template are absent.

- [ ] **Step 3: Add Flask imports and application to `app.py`**

Add `from flask import Flask, render_template, request` after the existing imports, then add:

```python
app = Flask(__name__)
```

Append:

```python
@app.route("/", methods=["GET", "POST"])
def index():
    url = ""
    error = None
    qr_data_uri = None
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        validated_url, error = validate_url(url)
        if validated_url:
            try:
                qr_data_uri = generate_qr_data_uri(validated_url)
            except Exception:
                app.logger.exception("QR code generation failed")
                error = "QR Code 產生失敗，請稍後再試。"
    return render_template("index.html", url=url, error=error, qr_data_uri=qr_data_uri)


if __name__ == "__main__":
    app.run(debug=False)
```

- [ ] **Step 4: Create `templates/index.html`**

```html
<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>網址 QR Code 產生器</title>
  <style>
    :root { font-family: system-ui, sans-serif; color: #172033; }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 24px; background: #f4f7fb; }
    main { width: min(100%, 560px); padding: clamp(24px, 6vw, 40px); background: white; border-radius: 20px; box-shadow: 0 18px 50px #1720331f; }
    h1 { margin: 0 0 8px; font-size: clamp(1.65rem, 6vw, 2.2rem); }
    .intro, .url { color: #526079; overflow-wrap: anywhere; }
    label { display: block; margin: 24px 0 8px; font-weight: 700; }
    input, button { width: 100%; min-height: 48px; border-radius: 10px; font: inherit; }
    input { padding: 11px 13px; border: 1px solid #b8c2d4; }
    input:focus { outline: 3px solid #bcd7ff; border-color: #1769d2; }
    button { margin-top: 12px; border: 0; background: #1769d2; color: white; font-weight: 700; cursor: pointer; }
    .error { padding: 12px; border-radius: 10px; background: #fff0f0; color: #a11d27; }
    .result { margin-top: 28px; padding-top: 24px; border-top: 1px solid #e2e7ef; text-align: center; }
    .result img { width: min(100%, 300px); height: auto; }
  </style>
</head>
<body>
  <main>
    <h1>網址 QR Code 產生器</h1>
    <p class="intro">輸入完整的 HTTP 或 HTTPS 網址，即可產生 QR Code。</p>
    <form method="post">
      <label for="url">網址</label>
      <input id="url" name="url" type="url" value="{{ url }}" placeholder="https://example.com" required>
      <button type="submit">產生 QR Code</button>
    </form>
    {% if error %}<p class="error" role="alert">{{ error }}</p>{% endif %}
    {% if qr_data_uri %}
      <section class="result" aria-live="polite">
        <h2>你的 QR Code</h2>
        <img src="{{ qr_data_uri }}" alt="網址 {{ url }} 的 QR Code">
        <p class="url">{{ url }}</p>
      </section>
    {% endif %}
  </main>
</body>
</html>
```

- [ ] **Step 5: Verify the web page and commit**

Run: `.venv/bin/pytest -v`

Expected: all helper and route cases pass; the failure test logs an exception but exposes only the generic message.

```bash
git add app.py templates/index.html tests/test_app.py
git commit -m "feat: add Flask QR code web interface"
```

### Task 3: Documentation and End-to-End Verification

**Files:**
- Create: `README.md`

**Interfaces:**
- Consumes: Completed application and commands from Tasks 1–2.
- Produces: Reproducible Chinese setup, test, and local-run instructions.

- [ ] **Step 1: Create `README.md`**

````markdown
# Flask 網址 QR Code 產生器

輸入完整的 `http://` 或 `https://` 網址，由 Flask 在記憶體中產生 QR Code。程式不會造訪或儲存輸入的網址，也不會把圖片寫入磁碟。

## 安裝與測試

需要 Python 3.10 或更新版本。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/pytest -v
```

## 本機啟動

```bash
.venv/bin/python app.py
```

開啟 <http://127.0.0.1:5000>。Flask 內建伺服器僅供本機開發，正式環境需另行配置生產級 WSGI 伺服器。
````

- [ ] **Step 2: Verify dependencies and tests**

Run:

```bash
.venv/bin/python --version
.venv/bin/python -m pip check
.venv/bin/pytest -v
```

Expected: Python is 3.10+, `pip check` reports no broken requirements, and all tests pass.

- [ ] **Step 3: Run local smoke and visual checks**

Start `.venv/bin/python app.py`. In another terminal run:

```bash
curl -sS http://127.0.0.1:5000/ | grep '網址 QR Code 產生器'
curl -sS -X POST -d 'url=https://example.com' http://127.0.0.1:5000/ | grep 'data:image/png;base64,'
```

Expected: both searches match. At desktop and mobile widths, confirm no horizontal scrolling, visible focus, legible errors, and an undistorted QR image. Scan the result and confirm it contains exactly `https://example.com`.

- [ ] **Step 4: Commit docs and run final verification**

```bash
git add README.md
git commit -m "docs: add QR generator setup and usage"
.venv/bin/pytest -v
git status --short
```

Expected: all tests pass and `git status --short` has no output.
