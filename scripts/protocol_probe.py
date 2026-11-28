"""Real SDK wire checks, intentionally separate from mocked unit tests."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client


async def check(read, write):
    async with ClientSession(read, write) as session:
        init = await session.initialize()
        listing = await session.list_tools()
        assert len(listing.tools) == 4
        for t in listing.tools:
            assert t.annotations.readOnlyHint and not t.annotations.destructiveHint
        r = await session.call_tool(
            "search_assets",
            {
                "request": {
                    "query": "wood floor",
                    "sources": ["polyhaven"],
                    "page_size": 2,
                    "preview_count": 0,
                }
            },
        )
        assert not r.isError and len(r.structuredContent["results"]) == 2
        uid = r.structuredContent["results"][0]["asset"]["asset_id"]
        refs = [{"source": "polyhaven", "asset_id": uid}]
        d = await session.call_tool("get_asset_details", {"request": refs[0]})
        assert not d.isError and d.structuredContent["asset"]["asset_id"] == uid
        p = await session.call_tool("get_asset_previews", {"request": refs[0]})
        assert not p.isError and any(c.type == "image" for c in p.content)
        c = await session.call_tool("compare_assets", {"request": {"assets": refs, "preview_count": 0}})
        assert not c.isError and c.structuredContent["results"]
        bad = await session.call_tool(
            "get_asset_details", {"request": {"source": "polyhaven", "asset_id": "../etc/passwd"}}
        )
        assert bad.isError
        return {
            "initialize": init.model_dump(mode="json"),
            "tool_count": len(listing.tools),
            "annotations": {t.name: t.annotations.model_dump() for t in listing.tools},
            "all_four_calls": "passed",
            "structuredContent": "passed",
            "ImageContent": "passed",
            "invalid_input": "passed",
            "asset_id": uid,
        }


async def main():
    if len(sys.argv) > 1:
        async with streamable_http_client(sys.argv[1]) as (r, w, _):
            report = await check(r, w)
        transport = "http"
    else:
        async with stdio_client(
            StdioServerParameters(command=sys.executable, args=["-m", "art_asset_mcp.server"])
        ) as (r, w):
            report = await check(r, w)
        transport = "stdio"
    Path("artifacts").mkdir(exist_ok=True)
    Path(f"artifacts/protocol-{transport}.json").write_text(json.dumps(report, indent=2))
    print(transport, "PASS", report["asset_id"])


asyncio.run(main())
