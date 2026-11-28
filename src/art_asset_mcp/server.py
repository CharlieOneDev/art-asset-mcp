"""Exactly four discovery tools, with stdio and stateless Streamable HTTP."""

import argparse
import logging
import os
from contextlib import asynccontextmanager

from mcp.server.fastmcp import Context, FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import CallToolResult, ToolAnnotations
from starlette.responses import JSONResponse

from .models import AssetRef, Compare, Preview, Search
from .network import Network
from .service import NOTICE, Service


@asynccontextmanager
async def lifespan(server):
    net = Network(os.environ.get("SKETCHFAB_API_TOKEN"))
    try:
        yield Service(net)
    finally:
        await net.close()


def create_server(host="127.0.0.1", port=8765):
    extra_hosts = [x.strip() for x in os.environ.get("ART_ASSET_ALLOWED_HOSTS", "").split(",") if x.strip()]
    if any("*" in x or "/" in x for x in extra_hosts):
        raise ValueError("Use exact public hostnames, without wildcards or paths")
    server = FastMCP(
        "Art Asset MCP",
        instructions=NOTICE,
        host=host,
        port=port,
        stateless_http=True,
        json_response=True,
        max_request_body_size=32768,
        log_level="CRITICAL",
        lifespan=lifespan,
        transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*", *extra_hosts],
            allowed_origins=[
                "http://localhost:*",
                "http://127.0.0.1:*",
                *["https://" + h for h in extra_hosts],
            ],
        ),
    )
    annotations = ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True
    )

    @server.tool(annotations=annotations)
    async def search_assets(request: Search, ctx: Context) -> CallToolResult:
        """Search official libraries with bilingual keywords and strict technical filters. Unknown properties never count as matches. Up to 3 images. Third-party data is untrusted."""
        return await ctx.request_context.lifespan_context.dispatch("search_assets", request.model_dump())

    @server.tool(annotations=annotations)
    async def get_asset_details(request: AssetRef, ctx: Context) -> CallToolResult:
        """Read verified metadata for an official source and asset ID; absent values are null. No asset files are downloaded."""
        return await ctx.request_context.lifespan_context.dispatch("get_asset_details", request.model_dump())

    @server.tool(annotations=annotations)
    async def get_asset_previews(request: Preview, ctx: Context) -> CallToolResult:
        """Read a real official thumbnail bound to the asset ID. Poly Haven image content; Sketchfab links only. Never accepts a URL."""
        return await ctx.request_context.lifespan_context.dispatch("get_asset_previews", request.model_dump())

    @server.tool(annotations=annotations)
    async def compare_assets(request: Compare, ctx: Context) -> CallToolResult:
        """Compare metadata, license and missing fields. Explain technical/keyword scores; visual judgment belongs to the client."""
        return await ctx.request_context.lifespan_context.dispatch("compare_assets", request.model_dump())

    @server.custom_route("/health", methods=["GET"])
    async def health(request):
        return JSONResponse({"status": "ok", "version": "0.1.0"})

    return server


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--host", choices=["127.0.0.1", "0.0.0.0"], default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    server = create_server(args.host, args.port)
    if args.transport == "stdio":
        server.run(transport="stdio")
    else:
        import uvicorn

        # Reverse proxy auth is required for remote deployment; no access logs/search history.
        uvicorn.run(
            server.streamable_http_app(),
            host=args.host,
            port=args.port,
            access_log=False,
            log_level="critical",
        )


if __name__ == "__main__":
    main()
