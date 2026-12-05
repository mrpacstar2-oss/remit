"""Exercise local or deployed Render service without provisioned credentials."""
import asyncio
from pathlib import Path
import sys

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

URL = sys.argv[1].rstrip("/")
HOST = sys.argv[2] if len(sys.argv) > 2 else None
HEADERS = {"Host": HOST, "Origin": f"https://{HOST}"} if HOST else {}
EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "invoices" / "invoices.rmt"


async def smoke():
    async with httpx2.AsyncClient(headers=HEADERS, timeout=90) as client:
        h = await client.get(URL + "/health")
        assert h.status_code == 200 and h.text == "ok", (h.status_code, h.text)
        demo = await client.get(URL + "/try.html")
        assert demo.status_code == 200 and 'fetch("api/check"' in demo.text
        check = await client.post(URL + "/api/check", json={
            "program": EXAMPLE.read_text(encoding="utf-8"),
            "example": "invoices",
            "manifest": True,
        })
        assert check.status_code == 200 and check.json()["ok"] and check.json()["manifest"], check.text
        async with streamable_http_client(URL + "/mcp", http_client=client) as (read, write):
            async with ClientSession(read, write) as mcp:
                found = await mcp.initialize()
                assert found.server_info.name == "remit", found
                tools = {t.name for t in (await mcp.list_tools()).tools}
                assert len(tools) == 6 and "remit_check" in tools, tools
                answer = await mcp.call_tool("remit_examples", {})
                assert not answer.is_error and answer.content
        if HOST:
            async with client.stream("GET", URL + "/mcp", headers={"Host": "not-remit.invalid"}) as bad:
                assert bad.status_code == 421, bad.status_code
            async with client.stream("GET", URL + "/mcp", headers={"Origin": "https://not-remit.invalid"}) as bad:
                assert bad.status_code == 403, bad.status_code
    print("PASS health, demo, check+manifest, MCP initialize, six tools, and offline tool call")


asyncio.run(smoke())
