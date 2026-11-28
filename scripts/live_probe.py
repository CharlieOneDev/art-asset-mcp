"""Opt-in live metadata/thumbnail probe; never fetches binary assets."""

import asyncio
import json
from pathlib import Path

from art_asset_mcp.network import Network
from art_asset_mcp.service import Service

CASES = [
    ("Dark walnut wooden floor PBR.", "texture"),
    ("Fine plaster interior wall PBR.", "texture"),
    ("Realistic knitted fabric material.", "texture"),
    ("Modern wooden bedside table.", "model"),
    ("High-quality cozy interior decoration.", "model"),
    ("Stylized realistic female character with rig.", "model"),
    ("Warm indoor HDRI.", "hdri"),
]


async def main():
    net = Network()
    service = Service(net)
    report = []
    try:
        for query, kind in CASES:
            filters = {"asset_type": kind}
            if "with rig" in query:
                filters["rigged"] = True
            r = await service.dispatch(
                "search_assets", {"query": query, "filters": filters, "preview_count": 0}
            )
            data = r.structuredContent
            report.append({"query": query, "error": r.isError, "data": data})
            print(
                query,
                "results=",
                len(data.get("results", [])),
                "errors=",
                data.get("errors", data.get("error")),
            )
        first = report[0]["data"].get("results", [])
        if first:
            uid = first[0]["asset"]["asset_id"]
            details = await service.dispatch("get_asset_details", {"source": "polyhaven", "asset_id": uid})
            preview = await service.dispatch("get_asset_previews", {"source": "polyhaven", "asset_id": uid})
            report.append(
                {
                    "details": details.structuredContent,
                    "previews": preview.structuredContent,
                    "image_count": sum(x.type == "image" for x in preview.content),
                }
            )
        Path("artifacts").mkdir(exist_ok=True)
        Path("artifacts/live-results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    finally:
        await net.close()


asyncio.run(main())
