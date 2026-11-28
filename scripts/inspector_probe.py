"""Run official Inspector CLI against an isolated server. Requires Node/npm."""

import json
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
python = root / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
config = root / "artifacts/inspector-config.json"
config.parent.mkdir(exist_ok=True)
config.write_text(
    json.dumps(
        {
            "mcpServers": {
                "art": {"command": str(python), "args": ["-m", "art_asset_mcp.server"], "cwd": str(root)}
            }
        }
    )
)
base = [
    "npm",
    "exec",
    "--cache",
    os.environ.get("ART_NPM_CACHE", str(root / "artifacts/npm-cache")),
    "--yes",
    "--package",
    "@modelcontextprotocol/inspector@2.13.0",
    "--",
    "mcp-inspector",
    "--cli",
    "--config",
    str(config),
    "--server",
    "art",
    "--format",
    "json",
]
cases = [
    ("list", ["--method", "tools/list", "--strict"]),
    (
        "search",
        [
            "--method",
            "tools/call",
            "--tool-name",
            "search_assets",
            "--tool-args-json",
            json.dumps({"request": {"query": "wood floor", "page_size": 2, "preview_count": 0}}),
        ],
    ),
    (
        "details",
        [
            "--method",
            "tools/call",
            "--tool-name",
            "get_asset_details",
            "--tool-args-json",
            json.dumps({"request": {"source": "polyhaven", "asset_id": "dark_wooden_planks"}}),
        ],
    ),
    (
        "previews",
        [
            "--method",
            "tools/call",
            "--tool-name",
            "get_asset_previews",
            "--tool-args-json",
            json.dumps({"request": {"source": "polyhaven", "asset_id": "dark_wooden_planks"}}),
        ],
    ),
    (
        "compare",
        [
            "--method",
            "tools/call",
            "--tool-name",
            "compare_assets",
            "--tool-args-json",
            json.dumps(
                {
                    "request": {
                        "assets": [{"source": "polyhaven", "asset_id": "dark_wooden_planks"}],
                        "preview_count": 0,
                    }
                }
            ),
        ],
    ),
    (
        "invalid",
        [
            "--method",
            "tools/call",
            "--tool-name",
            "get_asset_details",
            "--tool-args-json",
            json.dumps({"request": {"source": "polyhaven", "asset_id": "../etc/passwd"}}),
        ],
    ),
]
summary = []
for name, args in cases:
    result = subprocess.run(base + args, capture_output=True, text=True, timeout=120, cwd=root)
    (root / f"artifacts/inspector-{name}.json").write_text(result.stdout)
    (root / f"artifacts/inspector-{name}.stderr").write_text(result.stderr)
    summary.append({"case": name, "exit_code": result.returncode})
    print(name, result.returncode, flush=True)
(root / "artifacts/inspector-summary.json").write_text(json.dumps(summary, indent=2))
