"""Graph wiring, interrupt/resume, and the two-retry cap.

External APIs and the LLM are not called. Search and analysis nodes are stubs.
"""

from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from src.agent.graph import build_graph
from src.agent.state import initial_state


def _graph():
    return build_graph(MemorySaver())


def _interrupt_questions(result: dict) -> list[str]:
    interrupts = result.get("__interrupt__") or ()
    assert interrupts, "expected the graph to pause"
    payload = interrupts[0].value
    assert payload["type"] == "clarification"
    return payload["questions"]


def test_graph_contains_required_nodes():
    graph = _graph()
    names = set(graph.get_graph().nodes)
    expected = {
        "intake_request",
        "check_request_clarity",
        "clarify_with_user",
        "plan_search",
        "search_agent",
        "execute_jobs_tool",
        "deduplicate_and_normalize",
        "check_posting_count",
        "broaden_search",
        "analyse_market",
        "generate_market_brief",
        "validate_and_export",
    }
    assert expected <= names


def test_clear_request_skips_clarification_and_stops_after_two_retries():
    graph = _graph()
    config = {"configurable": {"thread_id": "clear-request"}}
    result = graph.invoke(
        initial_state(
            role="Data Analyst",
            location="Bangalore",
            seniority="Mid-level",
            work_mode="On-site",
            currency="INR",
        ),
        config,
    )

    assert "__interrupt__" not in result
    assert result["clarification_rounds"] == 0
    assert result["clarification_required"] is False
    assert result["search_plan"]["primary_job_title"] == "Data Analyst"
    assert result["search_plan"]["status"] == "skeleton"
    assert result["retry_count"] == 2
    assert result["search_status"] == "retries_exhausted"
    assert result["job_postings"] == []
    assert result["market_brief"] is None
    broaden_notes = [note for note in result["run_notes"] if note.startswith("broaden_search")]
    assert len(broaden_notes) == 2
    assert any("No live postings were fetched" in note for note in result["run_notes"])


def test_ambiguous_request_interrupts_and_resumes_on_the_same_thread():
    graph = _graph()
    thread_id = "ambiguous-request"
    config = {"configurable": {"thread_id": thread_id}}
    paused = graph.invoke(
        initial_state(role="Engineer", location="Texas"),
        config,
    )

    questions = _interrupt_questions(paused)
    assert len(questions) == 3
    assert "discipline" in questions[0].lower()
    assert "texas" in questions[1].lower()
    assert "seniority" in questions[2].lower()

    snapshot = graph.get_state(config)
    assert snapshot.config["configurable"]["thread_id"] == thread_id
    assert "clarify_with_user" in snapshot.next

    resumed = graph.invoke(
        Command(
            resume={
                questions[0]: "Data Engineer",
                questions[1]: "Austin",
                questions[2]: "Senior",
            }
        ),
        config,
    )

    assert graph.get_state(config).config["configurable"]["thread_id"] == thread_id
    assert "__interrupt__" not in resumed
    assert resumed["role"] == "Data Engineer"
    assert resumed["location"] == "Austin"
    assert resumed["seniority"] == "Senior"
    assert resumed["clarification_rounds"] == 1
    assert resumed["retry_count"] == 2
    assert resumed["search_status"] == "retries_exhausted"


def test_incomplete_clarification_does_not_interrupt_twice():
    graph = _graph()
    config = {"configurable": {"thread_id": "vague-answers"}}
    paused = graph.invoke(initial_state(role="Engineer", location="Texas"), config)
    questions = _interrupt_questions(paused)

    resumed = graph.invoke(
        Command(resume={questions[0]: "Engineer", questions[1]: "Texas", questions[2]: ""}),
        config,
    )

    assert "__interrupt__" not in resumed
    assert resumed["clarification_rounds"] == 1
    assert resumed["assumptions"]
    assert any("Mid-level" in item for item in resumed["assumptions"])
    assert resumed["seniority"] == "Mid-level"


def test_invalid_request_stops_before_clarification():
    graph = _graph()
    result = graph.invoke(
        initial_state(role=" ", location=""),
        {"configurable": {"thread_id": "invalid"}},
    )
    assert result["search_status"] == "invalid_request"
    assert result["search_plan"] is None
    assert "__interrupt__" not in result
