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
