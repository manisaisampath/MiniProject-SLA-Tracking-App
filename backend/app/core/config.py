import os
from urllib.parse import urlsplit


def frontend_origin() -> str:
    origin = os.environ.get("FRONTEND_ORIGIN", "http://127.0.0.1:5173").strip()
    parsed = urlsplit(origin)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("FRONTEND_ORIGIN must be a single HTTP(S) origin.")
    return f"{parsed.scheme}://{parsed.netloc}"
