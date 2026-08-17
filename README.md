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
