# Federal Government MCP Template

A template for building [MCP](https://modelcontextprotocol.io) servers that expose federal government datasets to Claude and other MCP-compatible clients.

Built with [FastMCP](https://github.com/jlowin/fastmcp) and [uv](https://docs.astral.sh/uv/).

---

## Repo Structure

```
fed-gov-mcp-template/
├── src/
│   └── fed_gov_mcp/
│       ├── __init__.py
│       ├── server.py          # FastMCP app + tool registration
│       ├── config.py          # Settings loaded from env vars / .env
│       └── tools/
│           ├── __init__.py    # register_tools() aggregator
│           └── example.py     # Placeholder tool — replace with your API
├── tests/
│   └── test_tools.py
├── .github/
│   └── workflows/ci.yml       # Lint + test on push/PR
├── Dockerfile                 # For remote HTTP deployment
├── .env.example               # Copy to .env and fill in
├── DEPLOYMENT.md              # Remote deployment guide
├── pyproject.toml
└── main.py                    # Root entry point
```

---

## Getting Started

### Prerequisites

- [uv](https://docs.astral.sh/uv/) — `pip install uv` or `brew install uv`

### Install

```bash
cp .env.example .env
uv sync
```

### Run

```bash
uv run python main.py
# or
uv run fed-gov-mcp
```

The server starts in `stdio` mode by default — it communicates over stdin/stdout using JSON-RPC, which is how Claude Desktop and Claude Code connect to local MCP servers.

---

## Adding Your First Tool

Each federal dataset integration lives in its own file under `src/fed_gov_mcp/tools/`.

**Step 1 — Create a tool file:**

```python
# src/fed_gov_mcp/tools/census.py
import httpx
from fastmcp import FastMCP

from ..config import settings


def register_census_tools(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_state_population(state_fips: str, year: int = 2022) -> dict:
        """Get ACS population estimate for a US state.

        Data source: Census Bureau ACS 1-Year Estimates.
        Updated annually; ~1 year lag (2022 data released late 2023).

        Args:
            state_fips: 2-digit FIPS code (e.g. "06" for California).
            year: Survey year (2010–2022).

        Returns:
            Dict with state name and population estimate.
        """
        with httpx.Client(timeout=30.0) as client:
            response = client.get(
                f"https://api.census.gov/data/{year}/acs/acs1",
                params={
                    "get": "B01001_001E,NAME",
                    "for": f"state:{state_fips}",
                    "key": settings.census_api_key,
                },
            )
            response.raise_for_status()
            header, *rows = response.json()
            return dict(zip(header, rows[0])) if rows else {}
```

**Step 2 — Wire it up in `tools/__init__.py`:**

```python
from .census import register_census_tools

def register_tools(mcp: FastMCP) -> None:
    register_example_tools(mcp)
    register_census_tools(mcp)
```

**Step 3 — Add any API keys to `config.py`:**

```python
class Settings(BaseSettings):
    ...
    census_api_key: str = ""  # https://api.census.gov/data/key_signup.html
```

And document it in `.env.example`:

```
CENSUS_API_KEY=your_key_here
```

---

## Configuration

All settings are loaded from environment variables (or `.env`).

| Variable | Default | Description |
|---|---|---|
| `MCP_TRANSPORT` | `stdio` | `stdio` for local, `streamable-http` for remote |
| `MCP_HOST` | `0.0.0.0` | Bind address (HTTP mode only) |
| `MCP_PORT` | `8000` | Port (HTTP mode only) |

Add dataset-specific keys as typed fields in `src/fed_gov_mcp/config.py`.

---

## Connecting to Claude

### Claude Code (local stdio)

Add to your project's `.claude/settings.json` or user MCP settings:

```json
{
  "mcpServers": {
    "fed-gov-mcp": {
      "command": "uv",
      "args": ["run", "fed-gov-mcp"],
      "cwd": "/absolute/path/to/fed-gov-mcp-template"
    }
  }
}
```

### Claude Desktop (local stdio)

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "fed-gov-mcp": {
      "command": "uv",
      "args": ["run", "fed-gov-mcp"],
      "cwd": "/absolute/path/to/fed-gov-mcp-template"
    }
  }
}
```

### Remote HTTP

See [DEPLOYMENT.md](DEPLOYMENT.md) for cloud deployment instructions. Once deployed, connect with:

```json
{
  "mcpServers": {
    "fed-gov-mcp": {
      "type": "http",
      "url": "https://your-server.example.com/mcp"
    }
  }
}
```

---

## Development

```bash
# Install dev dependencies
uv sync --group dev

# Run tests
uv run pytest tests/ -v

# Lint
uv run ruff check .

# Format
uv run ruff format .
```

---

## Design Notes

### One file per dataset

Each federal API gets its own file in `tools/`. This keeps the tool list scannable and lets you add or remove an entire integration by touching two lines in `tools/__init__.py`.

### Return structured data, not prose

Return `dict`/`list` with consistent keys. Let Claude narrate and interpret the data rather than building narrative into your tool implementations.

### Document freshness explicitly

Federal datasets often have publication lags. State the update frequency and "as-of" date in your tool docstrings. Claude will surface this to users when relevant.

### Expose pagination parameters

Most federal APIs paginate. Either expose `offset`/`limit` to the caller, or handle multi-page fetches internally — but document which you chose and what the max sensible `limit` is.

### Use explicit timeouts

Federal APIs can be slow or intermittently unresponsive. Always pass `timeout=30.0` (or higher for large exports) to `httpx.Client`.

### Never cache without a timestamp

Reference data (state FIPS codes, agency lists) can be cached. Time-sensitive data (spending figures, health statistics) should not be cached without surfacing a `retrieved_at` or `as_of` field in the response.

---

## Remote Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md).
