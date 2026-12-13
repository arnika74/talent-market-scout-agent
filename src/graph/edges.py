
from src.graph.state import AgentState


def route_request(state: AgentState) -> str:
    """
    Decide whether the request is invalid,
    needs clarification, or is ready for planning.
    """

    if state.get("status") == "invalid_request":
        return "invalid"

    if state.get("request_is_clear", False):
        return "plan"

    return "clarify"


def route_job_search(state):
    """
    Decide whether to retry job search or continue.
    """

    unique_count = len(state.get("unique_postings", []))
    minimum_required = state.get("min_postings", 10)
    attempts = state.get("fetch_attempts", 0)

    if unique_count >= minimum_required:
        return "continue"

    if attempts < 3:
        return "retry"

    return "continue"

