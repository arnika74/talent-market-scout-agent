"""Typed state for the Talent Market Scout graph.

Each field is listed with the reason it exists. Nodes return partial updates.
Accumulating fields use reducers so a node can append without rewriting history.

Secrets such as API keys do not belong in this state.
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, NotRequired, TypedDict

from langgraph.graph.message import add_messages

from src.config import (
    DEFAULT_MAXIMUM_RETRIES,
    DEFAULT_MAXIMUM_TOOL_CALLS,
    DEFAULT_MINIMUM_TARGET_POSTINGS,
)


class TalentScoutState(TypedDict):
    """Shared state passed between every graph node.

    `total=False` is not used: LangGraph still accepts partial node updates.
    `NotRequired` marks values that are empty until a later node fills them.
    """

    # Hiring request. Set at intake and updated if the user clarifies.
    role: str
    location: str
    seniority: str
    work_mode: str
    currency: str

    # Human-in-the-loop. questions is what we ask; answers is what resume() returns.
    # rounds counts completed interrupts so we ask at most once, then assume.
    clarification_required: bool
    clarification_questions: list[str]
    clarification_answers: dict[str, str]
    clarification_rounds: int

    # Search plan as a plain dict (SearchPlan.model_dump()). None until planning.
    search_plan: NotRequired[dict[str, Any] | None]

    # Raw postings accumulated across the initial search and retries.
    # The reducer appends. Nodes must return only the new postings.
    job_postings: Annotated[list[dict[str, Any]], operator.add]

    # Deduped postings. Overwritten as a whole after each dedupe pass.
    unique_job_postings: list[dict[str, Any]]

    # Broadening budget. maximum_retries is 2 additional attempts after the first search.
    retry_count: int
    maximum_retries: int
    minimum_target_postings: int

    # Tool-calling budget. Stops the model from calling the jobs tool forever.
    tool_call_count: int
    maximum_tool_calls: int

    # Coarse status used by conditional edges and the UI.
    # Examples: pending, invalid_request, enough_postings, needs_broadening,
    # retries_exhausted, search_skipped_skeleton.
    search_status: str

    # Accumulated, non-secret error strings from the jobs API or the model.
    api_errors: Annotated[list[str], operator.add]

    # Demand, compensation, and skills payload. None until analysis runs.
    analysis_results: NotRequired[dict[str, Any] | None]

    # Validated MarketBrief as a dict, plus the exported report text.
    market_brief: NotRequired[dict[str, Any] | None]
    markdown_report: str
    json_report: str

    # Explicit assumptions and a human-readable trace of the run.
    assumptions: Annotated[list[str], operator.add]
    run_notes: Annotated[list[str], operator.add]

    # Chat messages, including model tool calls and tool results.
    messages: Annotated[list[Any], add_messages]


def initial_state(
    *,
    role: str,
    location: str,
    seniority: str = "",
    work_mode: str = "",
    currency: str = "",
    minimum_target_postings: int = DEFAULT_MINIMUM_TARGET_POSTINGS,
    maximum_retries: int = DEFAULT_MAXIMUM_RETRIES,
    maximum_tool_calls: int = DEFAULT_MAXIMUM_TOOL_CALLS,
) -> TalentScoutState:
    """Build a complete starting state for one research run."""
    return {
        "role": role.strip(),
        "location": location.strip(),
        "seniority": seniority.strip(),
        "work_mode": work_mode.strip(),
        "currency": currency.strip(),
        "clarification_required": False,
        "clarification_questions": [],
        "clarification_answers": {},
        "clarification_rounds": 0,
        "search_plan": None,
        "job_postings": [],
        "unique_job_postings": [],
        "retry_count": 0,
        "maximum_retries": maximum_retries,
        "minimum_target_postings": minimum_target_postings,
        "tool_call_count": 0,
        "maximum_tool_calls": maximum_tool_calls,
        "search_status": "pending",
        "api_errors": [],
        "analysis_results": None,
        "market_brief": None,
        "markdown_report": "",
        "json_report": "",
        "assumptions": [],
        "run_notes": [],
        "messages": [],
    }
