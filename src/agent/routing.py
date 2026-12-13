"""Conditional edges. These functions decide the next node. They do not call APIs."""

from __future__ import annotations

from typing import Literal

from langgraph.graph import END

from src.agent.state import TalentScoutState

ClarityRoute = Literal["clarify_with_user", "plan_search"]
IntakeRoute = Literal["check_request_clarity", "__end__"]
SearchRoute = Literal["execute_jobs_tool", "deduplicate_and_normalize"]
PostingRoute = Literal["broaden_search", "analyse_market"]


def _tool_calls(message: object) -> list:
    if isinstance(message, dict):
        return list(message.get("tool_calls") or [])
    return list(getattr(message, "tool_calls", None) or [])


def route_after_intake(state: TalentScoutState) -> IntakeRoute:
    """Stop early when the request has no role or location."""
    if state.get("search_status") == "invalid_request":
        return END
    return "check_request_clarity"


def route_after_clarity_check(state: TalentScoutState) -> ClarityRoute:
    """Ask the user only once. After that, planning continues with assumptions."""
    required = bool(state.get("clarification_required"))
    rounds = int(state.get("clarification_rounds") or 0)
    if required and rounds < 1:
        return "clarify_with_user"
    return "plan_search"


def route_after_search_agent(state: TalentScoutState) -> SearchRoute:
    """Continue the tool loop only when the model requested a tool and budget remains."""
    messages = state.get("messages") or []
    used = int(state.get("tool_call_count") or 0)
    limit = int(state.get("maximum_tool_calls") or 0)
    if messages and _tool_calls(messages[-1]) and used < limit:
        return "execute_jobs_tool"
    return "deduplicate_and_normalize"


def route_after_posting_check(state: TalentScoutState) -> PostingRoute:
    """Broaden at most `maximum_retries` times, then analyse whatever was found."""
    if state.get("search_status") == "needs_broadening":
        return "broaden_search"
    return "analyse_market"
