# Third-party notices

Art Asset MCP is independently implemented. No Blender MCP executable source, game code,
scene data, or downloaded asset files are included.

## Reference implementation

Reviewed [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)
at commit `61054367896ada03694f71591fdbacedb05a5e76` (checked 2026-11-29 JST).
Read `addon.py` search_polyhaven_assets, get_polyhaven_asset_preview,
search_sketchfab_models and get_sketchfab_model_preview, and `src/blender_mcp/server.py`
_preview_images. These informed API behavior only. No Blender add-on was installed.
The upstream reference license is reproduced for attribution:

```text
MIT License

Copyright (c) 2025 Siddharth Ahuja

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.```

## Providers and dependencies

Powered by Poly Haven. Asset license: CC0; live API attribution and User-Agent
requirements are separate. We call their API, do not incorporate their AGPL API server code.
Sketchfab content keeps its author and API-reported individual license; unknown licenses
remain null. Thumbnail redistribution terms remain unverified; only original links are returned.

Runtime dependencies retain their own notices: MCP Python SDK (MIT), httpx and httpcore
(BSD-3-Clause), Pydantic (MIT), Pillow (HPND), Uvicorn (BSD-3-Clause), and their transitive
dependencies. Consult installed distribution metadata and upstream licenses before distribution.
The lock file records exact resolved distributions; this notice does not relicense them.

The MIT license of this project grants no additional rights to third-party assets.
