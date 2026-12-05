"""Entry point for the independent Render preview; no live adapters or VPS access."""
import os
from pathlib import Path
from urllib.parse import urlsplit

import uvicorn

from remit.mcp_server import make_http_app

ROOT = Path(__file__).resolve().parent.parent


def make_render_app():
    website = urlsplit(os.environ["REMIT_WEBSITE_URL"])
    if website.scheme != "https" or not website.hostname or website.netloc != website.hostname:
        raise ValueError("REMIT_WEBSITE_URL must use HTTPS with a hostname.")
    preview = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "")
    if preview and not preview.endswith(".onrender.com"):
        raise ValueError("Expected the Render-generated onrender.com hostname.")
    hosts = tuple(dict.fromkeys(host for host in (website.hostname, preview) if host))
    os.environ["REMIT_SITE_DIR"] = str(ROOT / "site")
    return make_http_app(None, os.environ.get("REMIT_USAGE_PATH", "/tmp/remit-usage.sqlite"),
                         int(os.environ.get("REMIT_FREE_MONTHLY", "2000")),
                         public_hosts=hosts)


if __name__ == "__main__":
    uvicorn.run(make_render_app(), host="0.0.0.0", port=int(os.environ["PORT"]))
