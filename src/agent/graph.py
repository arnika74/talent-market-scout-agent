"""Compile the Talent Market Scout StateGraph.

The module-level MemorySaver is process memory only. A new Python process
starts with an empty checkpoint store. Streamlit must reuse get_checkpointer()
and the same thread_id when it resumes a clarification.
"""

from __future__ import annotations

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from src.agent.nodes import (
    analyse_market,
    broaden_search,
    check_posting_count,
    check_request_clarity,
    clarify_with_user,
    deduplicate_and_normalize,
    execute_jobs_tool,
    generate_market_brief,
    intake_request,
    plan_search,
    search_agent,
    validate_and_export,
)
from src.agent.routing import (
    route_after_clarity_check,
    route_after_intake,
    route_after_posting_check,
    route_after_search_agent,
)
from src.agent.state import TalentScoutState

_checkpointer = MemorySaver()


def get_checkpointer() -> MemorySaver:
    """Return the process-wide in-memory checkpointer."""
    return _checkpointer


def build_graph(checkpointer: BaseCheckpointSaver | None = None):
    """Compile the graph. Pass a checkpointer in tests so runs stay isolated."""
    builder = StateGraph(TalentScoutState)

    builder.add_node("intake_request", intake_request)
    builder.add_node("check_request_clarity", check_request_clarity)
    builder.add_node("clarify_with_user", clarify_with_user)
    builder.add_node("plan_search", plan_search)
    builder.add_node("search_agent", search_agent)
    builder.add_node("execute_jobs_tool", execute_jobs_tool)
    builder.add_node("deduplicate_and_normalize", deduplicate_and_normalize)
    builder.add_node("check_posting_count", check_posting_count)
    builder.add_node("broaden_search", broaden_search)
    builder.add_node("analyse_market", analyse_market)
    builder.add_node("generate_market_brief", generate_market_brief)
    builder.add_node("validate_and_export", validate_and_export)

    builder.add_edge(START, "intake_request")
    builder.add_conditional_edges(
        "intake_request",
        route_after_intake,
        {
            "check_request_clarity": "check_request_clarity",
            END: END,
        },
    )
    builder.add_conditional_edges(
        "check_request_clarity",
        route_after_clarity_check,
        {
            "clarify_with_user": "clarify_with_user",
            "plan_search": "plan_search",
        },
    )
    builder.add_edge("clarify_with_user", "check_request_clarity")
    builder.add_edge("plan_search", "search_agent")
    builder.add_conditional_edges(
        "search_agent",
        route_after_search_agent,
        {
            "execute_jobs_tool": "execute_jobs_tool",
            "deduplicate_and_normalize": "deduplicate_and_normalize",
        },
    )
    builder.add_edge("execute_jobs_tool", "search_agent")
    builder.add_edge("deduplicate_and_normalize", "check_posting_count")
    builder.add_conditional_edges(
        "check_posting_count",
        route_after_posting_check,
        {
            "broaden_search": "broaden_search",
            "analyse_market": "analyse_market",
        },
    )
    builder.add_edge("broaden_search", "search_agent")
    builder.add_edge("analyse_market", "generate_market_brief")
    builder.add_edge("generate_market_brief", "validate_and_export")
    builder.add_edge("validate_and_export", END)

    return builder.compile(checkpointer=checkpointer or _checkpointer)
