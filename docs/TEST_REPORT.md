# v0.1.0 test report

Executed 2026-11-29 JST on macOS arm64, CPython 3.12.16, uv 0.13.10,
MCP Python SDK 1.30.0, httpx 0.28.1, httpcore 1.0.9 and Pillow 12.3.0.
The complete dependency resolution is in `uv.lock`.

## Results

| Check | Result |
|---|---|
| Mock/unit suite | **53 passed**, 1 opt-in live test skipped in default run |
| Explicit live pytest integration | **Passed** (Poly Haven) |
| Seven real discovery scenarios | Six returned candidates; strict rigged-character query returned zero verified matches |
| Real detail/preview | Passed: dark_wooden_planks, author Amal Kumar, CC0, one asset-bound ImageContent |
| Packaging | Local wheel/sdist built; wheel installed in a clean temporary environment and entry point passed; no private code or artifacts in package |
| Official SDK stdio | initialize, exact four tools, annotations, all four calls, structuredContent, ImageContent and invalid input passed |
| Official SDK Streamable HTTP | Same checks passed at `/mcp` |
| HTTP controls | health 200; invalid Host 421; invalid Origin 403; 40KB body 413 |
| MCP Inspector **2.13.0 CLI** | Strict tools/list and four calls exit 0; invalid ID exit 5 with tool_is_error as expected |
| Codex CLI **0.153.0** | Actual preview tool call succeeded, structured metadata available; client reported actual image inspection |
| Authenticated Sketchfab | **Untested**: no server credential configured |
| Cross-provider aggregation | Passed with mocks; real authenticated aggregation **Untested** |
| ChatGPT / Claude / Grok | **Untested**, including actual visual consumption |
| Docker / Linux / Windows / GitHub CI | **Untested in this local report**; Docker unavailable; consult GitHub Actions for subsequent cross-platform results |
| Existing Blender MCP | Read-only query succeeded; no changes made |
| Existing PlayCanvas MCP | **Not verified**: current instance on standby due to another owner of port 52000; no takeover |
| Secure MCP Tunnel | **Not provisioned / Untested** |

## Seven real query observations

All rows requested the indicated asset type. Default page size was 10, with preview_count=0
for the query sweep. Default sources included both libraries; each response explicitly
reported the absent Sketchfab credential without blocking Poly Haven.

| Query | Type | Returned | Representative candidates / interpretation |
|---|---|---:|---|
| Dark walnut wooden floor PBR. | texture | 10 | dark_wooden_planks, kitchen_wood, plank_flooring_04; partial keyword matches, walnut species not independently verified |
| Fine plaster interior wall PBR. | texture | 10 | beige_wall_002, blue_plaster_wall, concrete_wall_004; visual suitability must be inspected |
| Realistic knitted fabric material. | texture | 10 | caban, cotton_jersey, jersey_melange |
| Modern wooden bedside table. | model | 10 | modern_coffee_table_01, modern_coffee_table_02, modern_wooden_cabinet; partial matches, not verified bedside tables |
| High-quality cozy interior decoration. | model | 10 | wooden_bowl_01, Chandelier_02, CheeseBox_01; no quality score claimed |
| Stylized realistic female character with rig. | model + rigged=true | 0 | Poly Haven provided no verified rigging; Sketchfab unavailable without credential |
| Warm indoor HDRI. | hdri | 10 | abandoned_games_room_02, abandoned_tiled_room, abandoned_workshop; keyword match does not guarantee cozy ambience |

These are discovery candidates, not a curated claim that each meets the full brief.
A standalone detail/preview call used `dark_wooden_planks`; the returned thumbnail URL
contained the same asset ID, the API supplied the author, and the provider license page
supports CC0. A separate protocol search selected `aerial_wood_snips`; all four tool calls
were checked against that ID.

## Vision observation

The isolated Codex test called only `get_asset_previews` and reported that the image
showed a dark brown plank-covered sphere with visible seams and lighter weathered scuffs.
This is client-reported visual observation, not automated verification of aesthetic quality.
No other platform is marked compatible based solely on standard protocol support.

## Coverage and evidence

Unit tests cover address/route rejection, DNS rebinding and pinning, credentials isolation,
redirects, HTTP errors, timeouts, response size, compression, invalid images, mismatched IDs,
filter semantics/unknowns, secret redaction, malicious descriptions, bilingual tokens,
deduplication, pagination, source degradation and exact read-only tool registration.

Local raw evidence is gitignored under `artifacts/`: live-results.json, protocol-stdio.json,
protocol-http.json, inspector-*.json, http-security.json and codex-smoke.jsonl. Some contain
image base64 or client diagnostic paths; do not publish them without review. Tests do not
read user projects or download actual model/material/HDRI files.

Reproduce using README commands. Inspector evidence is **CLI**, not a manually observed
Inspector browser UI session. Test scripts deliberately opt into real network requests;
default pytest uses mocks. Packaging was built locally; no package or tagged release was published. Source repository publication is a separate, owner-authorized action.
