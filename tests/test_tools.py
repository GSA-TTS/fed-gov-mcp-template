"""Smoke tests for the MCP server."""

from fed_gov_mcp.config import settings
from fed_gov_mcp.server import mcp


def test_server_is_importable():
    assert mcp is not None


def test_server_has_name():
    assert mcp.name == "Federal Government MCP Server"


def test_default_transport_is_stdio():
    """Guard against accidentally shipping with a non-stdio default."""
    assert settings.mcp_transport == "stdio"


def test_example_tools_register_without_error():
    """Registration (defining the tool functions) should not raise."""
    from fastmcp import FastMCP

    from fed_gov_mcp.tools.example import register_example_tools

    test_server = FastMCP("test")
    register_example_tools(test_server)  # must not raise
