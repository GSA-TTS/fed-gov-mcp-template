"""Custom HTTP routes for the MCP server.

Only relevant when MCP_TRANSPORT=streamable-http. These routes are
registered on the FastMCP Starlette app alongside the MCP endpoint.

Add additional routes here (e.g. /ready, /version, /metrics) rather than
inline in server.py.
"""

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse


def register_routes(mcp: FastMCP) -> None:
    """Register custom HTTP routes with the server."""

    @mcp.custom_route("/health", methods=["GET"])
    async def health_check(request: Request) -> JSONResponse:
        return JSONResponse({"status": "healthy", "service": "mcp-server"})
