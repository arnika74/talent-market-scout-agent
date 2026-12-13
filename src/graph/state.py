
from typing import TypedDict, Optional, Any


class AgentState(TypedDict, total=False):
    """
    Shared state for the Talent Market Scout Agent.

    Every node in the LangGraph workflow can
    access and update this state.
    """

    # 1. Original hiring request
    role: str
    location: str
    seniority: Optional[str]
    work_mode: Optional[str]
    currency: str

    # 2. Human-in-the-loop information
    clarification_questions: list[str]
    clarification_answers: dict[str, str]
    request_is_clear: bool

    # 3. Search planning
    search_titles: list[str]
    date_range_days: int
    target_postings: int
    min_postings: int
    search_notes: list[str]

    # 4. Job collection
    postings: list[dict[str, Any]]
    unique_postings: list[dict[str, Any]]
    fetch_attempts: int
    fetch_errors: list[str]

    # 5. Market analysis
    analysis_batches: list[dict[str, Any]]
    market_analysis: dict[str, Any]

    # 6. Final report
    market_brief: dict[str, Any]
    market_brief_markdown: str
    report_file_paths: dict

    # 7. Workflow tracking
    status: str
    errors: list[str]
