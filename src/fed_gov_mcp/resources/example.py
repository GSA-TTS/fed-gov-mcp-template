"""Example resource module — replace or supplement with your own resources.

Resources expose static or semi-static data that Claude can read directly,
without invoking a tool. Good candidates:
  - API documentation or data dictionaries
  - Reference tables (FIPS codes, agency acronyms, field definitions)
  - Dataset schemas or column descriptions
  - Cached metadata that rarely changes

Pattern for each new resource group:
  1. Create a new file, e.g. resources/reference_data.py
  2. Define register_reference_data_resources(mcp: FastMCP) -> None
  3. Inside it, decorate functions with @mcp.resource("scheme://path")
  4. Import and call it from resources/__init__.py

Resource URI conventions:
  - Use a consistent scheme per dataset, e.g. "census://", "bls://"
  - Static resources (no parameters): @mcp.resource("scheme://path")
  - Parameterized resources:           @mcp.resource("scheme://path/{param}")
"""

from fastmcp import FastMCP


def register_example_resources(mcp: FastMCP) -> None:
    """Register example/placeholder resources with the server."""

    @mcp.resource("info://server")
    def server_info() -> str:
        """Basic information about this MCP server and its available datasets.

        Replace this with documentation specific to the APIs you expose.
        """
        return (
            "Federal Government MCP Server\n\n"
            "This server provides access to federal government datasets.\n"
            "Use the available tools to query specific datasets.\n\n"
            "Replace this resource with dataset-specific documentation,\n"
            "data dictionaries, or API reference material."
        )
