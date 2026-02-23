"""Root entry point — delegates to the packaged server module.

Run locally:
    uv run python main.py

Or via the installed script:
    uv run fed-gov-mcp
"""

from fed_gov_mcp.server import main

if __name__ == "__main__":
    main()
