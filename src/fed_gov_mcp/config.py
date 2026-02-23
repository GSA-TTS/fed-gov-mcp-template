"""Server configuration loaded from environment variables or .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """MCP server settings. Override any field via environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Transport: "stdio" for local use, "streamable-http" for remote deployment.
    mcp_transport: str = "stdio"
    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8000

    # ── Dataset API keys ──────────────────────────────────────────────────────
    # Add fields for each API key your tools need. Example:
    #   example_api_key: str = ""


settings = Settings()
