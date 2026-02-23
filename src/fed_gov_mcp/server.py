"""MCP server entry point.

Defines the FastMCP instance, sets its name and instructions, then delegates
tool registration to tools/__init__.py. Keep this file thin — put all tool
logic in tools/.
"""

from fastmcp import FastMCP

from .config import settings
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
