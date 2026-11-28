# Claude custom connector

Status: **Untested**, including image interpretation.

The official remote-connector guide states that connections originate from Anthropic's
cloud, including when using the desktop client. A localhost URL is insufficient.
Prepare a dedicated HTTPS endpoint on port 443 with an authenticated gateway; do not
expose a personal computer or reuse an unrelated tunnel. Add its `/mcp` URL in Claude's
custom connector settings, subject to account/administrator permissions.

Test initialize, the exact four tools, search, missing credentials, and preview. Ask the
model to describe actual image features; record whether ImageContent is received and
visually consumed. If not, use text, technical metadata and the original preview links.
A successful HTTP response alone is not a visual compatibility test.

Source: [Claude remote MCP connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp), reviewed 2026-11-29 JST.
