"""Example prompt module — replace or supplement with your own prompts.

Prompts are reusable message templates that users can invoke by name.
They appear in Claude's UI as slash commands or preset conversation starters.

Pattern for each new prompt group:
  1. Create a new file, e.g. prompts/data_exploration.py
  2. Define register_data_exploration_prompts(mcp: FastMCP) -> None
  3. Inside it, decorate functions with @mcp.prompt()
  4. Import and call it from prompts/__init__.py

Prompt design tips:
  - A prompt function returns a string (rendered as a user message) or a
    list of Message objects for multi-turn starters.
  - Parameters become the prompt's input fields in the UI.
  - Keep prompts dataset-agnostic where possible so they compose well
    with multiple tool modules.
"""

from fastmcp import FastMCP


def register_example_prompts(mcp: FastMCP) -> None:
    """Register example/placeholder prompts with the server."""

    @mcp.prompt()
    def explore_dataset(dataset_name: str, goal: str = "summarize") -> str:
        """Start an exploration session for a named federal dataset.

        Args:
            dataset_name: Human-readable name of the dataset to explore.
            goal: What to do — e.g. "summarize", "find trends", "compare years".
        """
        return (
            f"I want to {goal} the {dataset_name} dataset. "
            "Please start by describing what data is available, "
            "then help me investigate it step by step."
        )
