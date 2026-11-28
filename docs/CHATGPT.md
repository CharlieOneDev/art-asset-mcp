# ChatGPT private custom MCP connection

Status: **Untested** (no account-level connection or image-reading session performed).

Run the HTTP server on loopback. For private testing use the separate
[Secure MCP Tunnel procedure](TUNNEL.md). In ChatGPT web, open Plugins, add a custom
MCP server, select Tunnel under Connection, and select the newly created Art Asset
MCP tunnel. Configure authentication as required by the account and endpoint.
Workspace permissions apply. Do not submit to a public plugin directory.

A future remotely hosted connection needs a dedicated HTTPS `/mcp` endpoint and
appropriate authentication. The application provides Streamable HTTP, not a hosted
OAuth service. Do not assume a bare bearer-token gateway is accepted by every ChatGPT
configuration; integrate the documented authentication flow and test it first.

Acceptance: initialize; exactly four tools; call search and preview; confirm the model
can describe the actual image, separately from its caption. Until observed, ImageContent
visual consumption remains Untested. Use TextContent, structured metadata and original
preview URLs as a fallback. Do not claim quality from filenames alone.

Sources reviewed 2026-11-29 JST:
- [Custom MCP server](https://developers.openai.com/api/docs/guides/custom-mcp-server)
- [Secure MCP Tunnel](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels)
