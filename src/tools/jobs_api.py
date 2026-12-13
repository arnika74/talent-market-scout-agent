"""Adzuna jobs search tool.

The HTTP client is intentionally not implemented in this stage. The tool is
registered so the graph can host a ToolNode. It returns an error payload and
never fabricates postings.
"""

from __future__ import annotations

from langchain_core.tools import tool


@tool
def search_job_postings(
    job_title: str,
    location: str,
    country_code: str = "gb",
    page: int = 1,
    results_per_page: int = 20,
) -> dict:
    """Search live job postings in the Adzuna API.

    Args:
        job_title: Role title or keyword to search for.
        location: City or region passed to the API.
        country_code: Adzuna country code, such as gb, us, or in.
        page: Result page, starting at 1.
        results_per_page: Page size requested from the API.

    Returns:
        A dict with postings and an error field. Postings are empty until the
        real client is implemented. This tool does not invent listings.
    """
    return {
        "postings": [],
        "error": (
            "Adzuna search is not implemented yet. "
            f"No postings were fetched for {job_title!r} in {location!r} "
            f"({country_code}, page {page}, limit {results_per_page})."
        ),
        "source": "adzuna",
    }
