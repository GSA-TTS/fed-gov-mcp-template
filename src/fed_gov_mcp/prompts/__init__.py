"""Prompt registration aggregator.

Import each prompt module's register_*_prompts function here and call it
from register_prompts(). Mirrors the tools/__init__.py pattern.
"""

from fastmcp import FastMCP

from .example import register_example_prompts


def register_prompts(mcp: FastMCP) -> None:
    """Register all prompts with the MCP server instance."""
    register_example_prompts(mcp)

    # Add more prompt groups here as you build them:
    # from .data_exploration import register_data_exploration_prompts
    # register_data_exploration_prompts(mcp)
