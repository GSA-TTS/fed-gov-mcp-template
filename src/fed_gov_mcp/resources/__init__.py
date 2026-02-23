"""Resource registration aggregator.

Import each resource module's register_*_resources function here and call it
from register_resources(). Mirrors the tools/__init__.py pattern.
"""

from fastmcp import FastMCP

from .example import register_example_resources


def register_resources(mcp: FastMCP) -> None:
    """Register all resources with the MCP server instance."""
    register_example_resources(mcp)

    # Add more resource groups here as you build them:
    # from .reference_data import register_reference_data_resources
    # register_reference_data_resources(mcp)
