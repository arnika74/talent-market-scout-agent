"""Tools bound to the search-agent model."""

from __future__ import annotations

from langchain_core.tools import BaseTool

from src.tools.jobs_api import search_job_postings


def get_tools() -> list[BaseTool]:
    """Return the tools the search agent may call."""
    return [search_job_postings]
