"""Routing decisions independent of the compiled graph."""

from src.agent.nodes import check_posting_count
from src.agent.routing import route_after_posting_check, route_after_search_agent
from src.agent.state import initial_state


class _Message:
    def __init__(self, tool_calls):
        self.tool_calls = tool_calls


def test_enough_postings_go_to_analysis():
    state = initial_state(role="Data Analyst", location="Bangalore", minimum_target_postings=2)
    state["unique_job_postings"] = [{"job_id": "1"}, {"job_id": "2"}]
    state["retry_count"] = 0
    updated = check_posting_count(state)
    state.update(updated)
    assert updated["search_status"] == "enough_postings"
    assert route_after_posting_check(state) == "analyse_market"


def test_too_few_postings_broaden_until_retry_cap():
    state = initial_state(role="Data Analyst", location="Bangalore", minimum_target_postings=20)
    state["unique_job_postings"] = [{"job_id": "1"}]
    state["retry_count"] = 1
    state["maximum_retries"] = 2
    updated = check_posting_count(state)
    assert updated["search_status"] == "needs_broadening"
    assert route_after_posting_check({**state, **updated}) == "broaden_search"

    state["retry_count"] = 2
    updated = check_posting_count(state)
    assert updated["search_status"] == "retries_exhausted"
    assert route_after_posting_check({**state, **updated}) == "analyse_market"


def test_tool_call_routes_to_the_tool_node_until_the_budget_is_spent():
    state = initial_state(role="Data Analyst", location="Bangalore", maximum_tool_calls=1)
    state["messages"] = [_Message([{"name": "search_job_postings"}])]
    state["tool_call_count"] = 0
    assert route_after_search_agent(state) == "execute_jobs_tool"

    state["tool_call_count"] = 1
    assert route_after_search_agent(state) == "deduplicate_and_normalize"


def test_no_tool_call_leaves_the_search_loop():
    state = initial_state(role="Data Analyst", location="Bangalore")
    state["messages"] = [_Message([])]
    assert route_after_search_agent(state) == "deduplicate_and_normalize"
