# Independent private Secure MCP Tunnel

Status: **Not provisioned / Untested**. No existing tunnel or connector was edited.
This is for private testing only; public distribution needs dedicated HTTPS hosting.

1. Start `uv run --frozen art-asset-mcp --transport http` on `127.0.0.1:8765`.
2. In OpenAI Platform tunnel settings, manually create a new tunnel named for Art Asset
   MCP. Use a separate tunnel ID and profile, never the existing Blender profile. Associate
   the intended Platform organization and ChatGPT workspace. Obtain Tunnels Read + Manage
   for creation, and Read + Use for runtime, as applicable to your account.
3. Obtain the official tunnel-client through Platform/the official release link. Supply
   its runtime control-plane credential using a secret manager/environment, never a file
   in this repository or chat. This is separate from the Sketchfab API credential.
4. Follow `tunnel-client help quickstart` for the installed version. The documented HTTP
   init option is `--mcp-server-url http://127.0.0.1:8765/mcp`, with a new profile such as
   `art-asset-private` and the new `--tunnel-id`. Follow its HTTP sample instructions;
   do not blindly reuse the stdio sample or existing configuration.
5. Run `tunnel-client doctor --profile art-asset-private --explain`, then
   `tunnel-client run --profile art-asset-private`. Check readiness and local health.
6. Add a private custom MCP server in ChatGPT, choose Tunnel, and select the new ID.
   Test tool listing, a small search and one real preview. Record visual support as an
   observation. Stop the separate tunnel-client when testing is finished.

The Art Asset server itself only calls official asset APIs and preview CDN. The optional
external tunnel process separately communicates with OpenAI; it is not part of this
server's network allowlist. No incoming firewall port or public personal-computer
listener is required. If forwarded Host headers are rejected, use the tunnel's documented
local target configuration or add only its precise required hostname to
`ART_ASSET_ALLOWED_HOSTS`; never disable DNS-rebinding protection.

Source: [official Secure MCP Tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels).
