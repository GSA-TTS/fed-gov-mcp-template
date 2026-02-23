"""Example tool module — replace or supplement with your actual dataset tools.

Pattern for each new dataset integration:
  1. Create a new file, e.g. tools/census.py
  2. Define register_census_tools(mcp: FastMCP) -> None
  3. Inside it, decorate your functions with @mcp.tool()
  4. Import and call it from tools/__init__.py

Tool design tips for federal datasets:
  - Return dicts/lists with consistent keys; let Claude narrate the data.
  - Document update frequency and "as-of" date in the docstring.
  - Expose pagination params (offset/limit) or handle multi-page fetches
    internally — but document which you chose.
  - Use httpx with an explicit timeout; federal APIs can be slow.
  - Raise informative exceptions on HTTP errors (response.raise_for_status()).
"""

from fastmcp import FastMCP


def register_example_tools(mcp: FastMCP) -> None:
    """Register example/placeholder tools with the server."""

    @mcp.tool()
    def search_datasets(query: str, limit: int = 10) -> list[dict]:
        """Search federal datasets matching a query string.

        Replace this stub with a real API call, e.g. data.gov, BLS, Census.

        Args:
            query: Keywords to search across dataset titles and descriptions.
            limit: Maximum number of results to return (1–100).

        Returns:
            List of matching dataset metadata records.
        """
        # ── Example pattern for a JSON REST API ──────────────────────────────
        #
        # from ..config import settings
        #
        # with httpx.Client(timeout=30.0) as client:
        #     response = client.get(
        #         "https://api.example.gov/v1/datasets",
        #         params={"q": query, "rows": limit},
        #         headers={"X-API-Key": settings.example_api_key},
        #     )
        #     response.raise_for_status()
        #     return response.json().get("results", [])
        #
        # ─────────────────────────────────────────────────────────────────────
        raise NotImplementedError(
            "Replace this stub with your actual API implementation."
        )
