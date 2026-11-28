# Grok custom MCP connector

Status: **Untested**, including authentication interoperability and image interpretation.

The official connector documentation describes custom MCP connections and says Grok
cannot directly reach localhost/private addresses. For this project, prepare a dedicated
HTTPS `/mcp` deployment with authentication. Do not open a personal computer to the
internet and do not reuse the Blender tunnel. No third-party public tunnel is provisioned
by this project.

Add the endpoint in Grok's custom connector controls, subject to account or team
administrator permissions. Test initialize, tools/list, all four tools, structured data,
errors and real image reading. Use technical metadata and original preview links if the
client cannot consume ImageContent. Do not treat textual descriptions as proof of vision.

Sources reviewed 2026-11-29 JST:
- [Connectors](https://docs.x.ai/grok/connectors)
- [Custom MCP connectivity](https://docs.x.ai/grok/connectors/custom-mcp-tunneling)
