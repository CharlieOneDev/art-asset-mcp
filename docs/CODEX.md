# Codex

Status: **Tested with Codex CLI 0.153.0 on macOS, 2026-11-29 JST**. One actual
`get_asset_previews` call returned structured metadata and ImageContent; the client
reported seeing dark brown plank seams and weathered lighter scuffs. This establishes
that specific client/model path, not every Codex UI or model.

After `uv sync --frozen`, add a project-scoped configuration in a trusted checkout,
or manually add this uniquely named entry without replacing existing MCP entries:

```toml
[mcp_servers.art_asset]
command = "uv"
args = ["--directory", "/absolute/path/to/art-asset-mcp", "run", "--frozen", "art-asset-mcp"]
tool_timeout_sec = 100
env_vars = ["SKETCHFAB_API_TOKEN"]
```

On Windows use an absolute Windows directory. `codex mcp list` and `/mcp` show the
connection. The equivalent CLI command is `codex mcp add art_asset -- uv --directory
/absolute/path/to/art-asset-mcp run --frozen art-asset-mcp`.

For an already running local HTTP process:

```toml
[mcp_servers.art_asset_http]
url = "http://127.0.0.1:8765/mcp"
tool_timeout_sec = 100
```

Do not enable both entries unless you intentionally want duplicate tools. Restart the
client and ask it to call `get_asset_previews` with request source `polyhaven` and
asset_id `dark_wooden_planks`. Ask for visible features separately from metadata. If
images are not available, use returned text, technical fields and original preview URLs.

The automated test used ephemeral CLI `-c` settings and `--ignore-user-config`.
No persistent Codex, Blender or PlayCanvas configuration was edited.

Source: [official MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli).
