import base64
from io import BytesIO
from urllib.parse import urlparse

import qrcode
from flask import Flask, render_template, request


app = Flask(__name__)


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
