"""MCP server entry point.

Defines the FastMCP instance, then delegates registration to submodules:
  - tools/      dataset query tools
  - prompts/    reusable conversation starters
  - resources/  static or semi-static data Claude can read directly
  - routes.py   HTTP-only infrastructure (health check, etc.)

Keep this file thin — logic belongs in the submodules.
"""

from fastmcp import FastMCP

from .config import settings
from .prompts import register_prompts
from .resources import register_resources
from .routes import register_routes
from .tools import register_tools

mcp = FastMCP(
    name="Federal Government MCP Server",
    instructions=(
        "Provides tools for querying federal government datasets. "
        "Update this description to reflect the specific APIs you expose."
    ),
)

register_tools(mcp)
register_prompts(mcp)
register_resources(mcp)
register_routes(mcp)


def main() -> None:
    """Start the MCP server using the transport configured in settings."""
    if settings.mcp_transport == "stdio":
        mcp.run()
    else:
        mcp.run(
            transport=settings.mcp_transport,
            host=settings.mcp_host,
            port=settings.mcp_port,
        )


if __name__ == "__main__":
    main()
